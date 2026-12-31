"""Small things that every script needs."""
import json
import subprocess
from pathlib import Path

RATE = 48000
SHAPES = {"vertical": (1080, 1920), "square": (1080, 1080), "wide": (1920, 1080)}


class Problem(Exception):
    """A fault that the user or the agent can repair. The text says how."""


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        raise Problem(f"{path.name} is missing in {path.parent}") from None
    except json.JSONDecodeError as fault:
        raise Problem(f"{path.name} is not valid JSON: line {fault.lineno}, {fault.msg}") from None


def write_json(path, value):
    path.write_text(json.dumps(value, indent=1, ensure_ascii=False), encoding="utf-8")


def ffmpeg(*arguments, data=None):
    """Run the ffmpeg that comes with imageio-ffmpeg. Gives (what it wrote to stdout, its messages)."""
    from imageio_ffmpeg import get_ffmpeg_exe
    done = subprocess.run([get_ffmpeg_exe(), "-hide_banner", "-nostdin", "-y", *map(str, arguments)] if data is None else
                          [get_ffmpeg_exe(), "-hide_banner", "-y", *map(str, arguments)], input=data, capture_output=True,
                          stdin=subprocess.DEVNULL if data is None else None)
    messages = done.stderr.decode("utf-8", "replace")
    if done.returncode:
        raise Problem("ffmpeg stopped: " + " ".join(messages.strip().splitlines()[-2:]))
    return done.stdout, messages
