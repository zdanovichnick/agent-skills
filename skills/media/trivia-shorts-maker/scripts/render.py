"""Write the video, the cover and the post text."""
import re
import subprocess
from urllib.parse import unquote

from common import RATE, Problem
from screens import Screens
from sound import make_sound

FPS = 30


def write_video(quiz, target, draft):
    from imageio_ffmpeg import get_ffmpeg_exe
    screens, fps = Screens(quiz), 15 if draft else FPS
    wide, high = screens.size
    sound = target.with_name("sound.raw")
    sound.write_bytes(make_sound(quiz))
    size = f"scale={wide // 2}:{high // 2}:" if draft else "scale="
    command = [get_ffmpeg_exe(), "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{wide}x{high}", "-r", str(fps), "-i", "-",
               "-f", "s16le", "-ac", "2", "-ar", str(RATE), "-i", str(sound), "-vf", f"{size}out_color_matrix=bt709:out_range=tv,format=yuv420p",
               "-c:v", "libx264", "-preset", "veryfast" if draft else "medium", "-crf", "26" if draft else "18", "-colorspace", "bt709",
               "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", str(target)]
    count = round(quiz.length * fps)
    log = target.with_name("ffmpeg.log")
    with log.open("wb") as messages:
        work = subprocess.Popen(command, stdin=subprocess.PIPE, stderr=messages)
        try:
            for number in range(count):
                work.stdin.write(screens.frame(number / fps).tobytes())
                if number and number % (fps * 15) == 0:
                    print(f"{number * 100 // count} %", flush=True)
            work.stdin.close()
        except OSError:
            pass
        code = work.wait()
    text = log.read_text("utf-8", "replace").strip()
    log.unlink()
    sound.unlink()
    if code:
        raise Problem("ffmpeg could not write the video: " + text[-300:])
    return screens


def readable(url):
    """A link with its own letters in place of codes, when it stays one word."""
    plain = unquote(url)
    return plain if plain.isprintable() and not re.search(r"\s", plain) and "\ufffd" not in plain else url


def post_text(quiz):
    post = quiz.data["post"]
    label = {"sources": "Sources", "pictures": "Pictures", **(post.get("labels") or {})}
    lines = [post["title"], "", post["text"], "", " ".join(post["hashtags"])]
    urls = list(dict.fromkeys(question["proof"]["url"] for question in quiz.questions if question["proof"].get("url")))
    if urls:
        lines += ["", f"{label['sources']}:", *map(readable, urls)]
    credits = [f"{number}. {question['picture']['credit']}" for number, question in enumerate(quiz.questions, 1)
               if question.get("picture") and question["picture"]["credit"].strip().casefold() != "own picture"]
    if credits:
        lines += ["", f"{label['pictures']}:", *credits]
    return "\n".join(lines) + "\n"


def render(quiz, draft):
    target = quiz.folder / ("draft.mp4" if draft else "quiz.mp4")
    screens = write_video(quiz, target, draft)
    if not draft:
        screens.cover().save(quiz.folder / "cover.jpg", quality=93)
        (quiz.folder / "post.txt").write_text(post_text(quiz), encoding="utf-8")
    print(f"{target}: {quiz.length:.1f} seconds")
