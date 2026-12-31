"""Make the music, the clock and the bells from numbers. Nothing is downloaded, so nobody can claim the sound."""
import numpy as np

from common import RATE, ffmpeg

NOTES = {"bounce": ([(48, 52, 55), (45, 48, 52), (41, 45, 48), (43, 47, 50)], 112), "tense": ([(45, 48, 52), (45, 48, 53), (43, 47, 50), (44, 47, 52)], 100)}


def pitch(note):
    return 440 * 2 ** ((note - 69) / 12)


def tone(frequency, length, fade, shape=(1, 0.35, 0.12)):
    at = np.arange(round(length * RATE)) / RATE
    wave = sum(share * np.sin(2 * np.pi * frequency * (part + 1) * at) for part, share in enumerate(shape))
    return wave * np.exp(-at / fade) * np.minimum(at / 0.004, 1)


def add(track, sound, at, loud):
    start = round(at * RATE)
    end = min(len(track), start + len(sound))
    if 0 <= start < end:
        track[start:end] += loud * sound[:end - start]


def kick():
    at = np.arange(round(0.22 * RATE)) / RATE
    return np.sin(2 * np.pi * (48 * at + 9 * (1 - np.exp(-at * 28)))) * np.exp(-at / 0.07)


def hat(dice):
    noise = np.diff(dice.standard_normal(round(0.05 * RATE)), prepend=0)
    return noise * np.exp(-np.arange(len(noise)) / RATE / 0.012)


def music(kind, length):
    chords, speed = NOTES[kind]
    track, beat, dice = np.zeros(round(length * RATE)), 60 / speed, np.random.default_rng(3)
    drum, tap = kick(), hat(dice)
    for step in range(int(length / beat * 2) + 1):
        at, chord = step * beat / 2, chords[step // 8 % len(chords)]
        if step % 2 == 0:
            add(track, drum, at, 0.55)
        else:
            add(track, tap, at, 0.10)
        if kind == "bounce":
            if step % 4 == 0 or step % 8 == 3:
                add(track, tone(pitch(chord[0] - 12), 0.35, 0.16), at, 0.5)
            add(track, tone(pitch(chord[(0, 2, 1, 2, 0, 1, 2, 1)[step % 8]] + 24), 0.3, 0.10), at, 0.17)
        else:
            add(track, tone(pitch(chord[0] - 12), 0.28, 0.12), at, 0.55)
            if step % 8 in (0, 3, 6):
                for note in chord:
                    add(track, tone(pitch(note + 12), 0.5, 0.2), at, 0.10)
    return track


def effects(quiz, track):
    tick = tone(1480, 0.07, 0.012, (1, 0.5))
    last = tone(1980, 0.10, 0.022, (1, 0.5))
    dice = np.random.default_rng(5)
    sweep = np.convolve(dice.standard_normal(round(0.3 * RATE)), np.ones(24) / 24, "same") * np.hanning(round(0.3 * RATE))
    for screen in quiz.times:
        if screen["start"] > 0:
            add(track, sweep, screen["start"] - 0.1, 0.9)
        if screen["kind"] == "question":
            for second in range(quiz.seconds):
                add(track, last if quiz.seconds - second <= 2 else tick, screen["clock"] + second, 0.32)
            for place, note in enumerate((76, 79, 84)):
                add(track, tone(pitch(note), 0.7, 0.22), screen["reveal"] + 0.07 * place, 0.34)
        if screen["kind"] == "end":
            for place, note in enumerate((72, 76, 79, 84)):
                add(track, tone(pitch(note), 0.9, 0.3), screen["start"] + 0.1 * place, 0.26)


def make_sound(quiz):
    """The whole sound of the quiz as 16 bit stereo bytes, at -14 LUFS."""
    length = quiz.length
    kind = quiz.data.get("music", "bounce")
    back = np.zeros(round(length * RATE)) if kind == "none" else music(kind, length) * 0.5
    starts = {"hook": 0.0, "end": quiz.times[-1]["start"]}
    for screen in quiz.times[1:-1]:
        starts[f"q{screen['number']}"], starts[f"a{screen['number']}"] = screen["start"], screen["reveal"]
    voice = np.zeros_like(back)
    for name, (path, _) in quiz.voices.items():
        raw, _ = ffmpeg("-i", path, "-f", "f32le", "-ac", "1", "-ar", RATE, "-")
        spoken = np.frombuffer(raw, np.float32).astype(float)
        power = np.sqrt(np.mean(spoken ** 2)) if len(spoken) else 0
        if power > 1e-4:
            add(voice, spoken * min(0.16 / power, 20), starts[name] + 0.1, 1)
            begin, end = round(starts[name] * RATE), round((starts[name] + 0.2) * RATE) + len(spoken)
            back[begin:end] *= 0.32
    effects(quiz, back)
    whole = back + voice
    fade = min(len(whole), round(0.6 * RATE))
    whole[-fade:] *= np.linspace(1, 0, fade)
    whole = np.tanh(whole * 0.9)
    pcm = np.repeat((whole * 32000).astype("<i2")[:, None], 2, axis=1).tobytes()
    return level(pcm)


def level(pcm):
    plain = ("-f", "s16le", "-ac", "2", "-ar", RATE, "-i", "-")
    gain = -14.0 - loudness(pcm)
    done, _ = ffmpeg(*plain, "-af", f"volume={gain:.2f}dB,alimiter=limit=0.84:level=false", "-f", "s16le", "-ac", "2", "-ar", RATE, "-", data=pcm)
    return done


def loudness(pcm=None, path=None):
    source = ("-i", path) if path else ("-f", "s16le", "-ac", "2", "-ar", RATE, "-i", "-")
    _, text = ffmpeg(*source, "-vn", "-af", "ebur128", "-f", "null", "-", data=pcm)
    return float(text.rsplit("Integrated loudness:", 1)[1].split("I:")[1].split("LUFS")[0])
