"""Turn quiz.json into a finished quiz video.

python quiz.py check   FOLDER            find the faults in quiz.json and say how long the video will be
python quiz.py read    URL [WORD ...]    print the text of a page around each word, to copy a quote from it
python quiz.py prove   FOLDER            open the page behind each answer and look for the quote
python quiz.py render  FOLDER [--draft]  write quiz.mp4, cover.jpg and post.txt, or a small fast draft.mp4
python quiz.py inspect FOLDER            measure the video and put its moments on review.jpg
"""
import sys

try:
    import imageio_ffmpeg  # noqa: F401
    import numpy  # noqa: F401
    from PIL import Image  # noqa: F401
except ImportError:
    sys.exit("FIX: python -m pip install pillow numpy imageio-ffmpeg")

from common import Problem
from plan import Quiz
from proof import prove, read, unproven
from render import render
from review import inspect


def main(arguments):
    draft = "--draft" in arguments
    match [argument for argument in arguments if argument != "--draft"]:
        case ["read", url, *wanted]:
            return 0 if read(url, wanted) else 1
        case [("check" | "prove" | "render" | "inspect") as step, folder]:
            pass
        case _:
            print(__doc__)
            return 2
    try:
        quiz = Quiz(folder)
        good = quiz.check()
        if step == "check" or not good:
            quiz.report()
        if not good:
            return 1
        waiting = unproven(quiz)
        if step == "check":
            print(f"quiz.json is complete: {len(quiz.questions)} questions, {quiz.length:.0f} seconds, {len(quiz.voices)} voice files")
            if waiting:
                print(f"note: no proof yet for question {', '.join(map(str, waiting))}. Run prove")
            return 0
        if step == "prove":
            return 1 if prove(quiz) else 0
        if step == "inspect":
            return 1 if inspect(quiz) else 0
        if waiting and not draft:
            raise Problem(f"no proof for question {', '.join(map(str, waiting))}. Run prove first")
        render(quiz, draft)
        return 0
    except Problem as problem:
        print(f"FIX: {problem}")
        return 1


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main(sys.argv[1:]))
