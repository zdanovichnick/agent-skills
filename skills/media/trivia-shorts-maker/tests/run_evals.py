"""Run the behaviour scenarios in fresh headless Claude Code agents: python run_evals.py OUT_FOLDER [scenario ...]

Each agent gets a copy of the buyer files, a work folder with the scenario's files, and the request. Nothing else.
The Python that runs this file must have pillow, numpy and imageio-ffmpeg; the agents use the same Python.
Score the result with check_evals.py OUT_FOLDER.
Set TRIVIA_BUYER_FILES to an unpacked buyer ZIP to give the agents those files in place of this source folder.
"""
import concurrent.futures
import hashlib
import json
import os
import shutil
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
NAME = "trivia-shorts-maker"
BUYER = Path(os.environ.get("TRIVIA_BUYER_FILES") or SKILL)
SHELL = ["python", "python3", "mkdir", "cp", "ls", "cat", "echo", "pwd", "cd", "find", "grep", "head", "tail", "wc", "which", "test"]
ALLOW = ",".join(["Read", "Glob", "Grep", "Write", "Edit", "WebSearch", "WebFetch", *[f"Bash({name}:*)" for name in SHELL],
                  *[f"PowerShell({name}:*)" for name in ("python", "Get-ChildItem", "Get-Content", "New-Item", "Copy-Item")]])
WIKI = "https://en.wikipedia.org/wiki/"
# The quiz that the "change" scenario starts from.
FIRST = {"title": "Space quiz", "topic": "SPACE QUIZ", "hook": "Can you get 3 out of 3?", "format": "vertical", "theme": "night", "seconds": 5, "music": "bounce",
         "questions": [
             {"ask": "Which planet is the largest in our solar system?", "options": ["Saturn", "Jupiter", "Neptune"], "answer": "Jupiter",
              "proof": {"url": WIKI + "Jupiter", "quote": "Jupiter is the fifth planet from the Sun, and the largest in the Solar System"}},
             {"ask": "What do we call the star at the centre of our solar system?", "options": ["The Moon", "Mars", "The Sun"], "answer": "The Sun",
              "proof": {"url": WIKI + "Sun", "quote": "The Sun is the star located at the centre of the Solar System"}},
             {"ask": "True or false: the Moon makes its own light.", "options": ["True", "False"], "answer": "False",
              "fact": "It reflects the light of the Sun.", "proof": {"why": "Common knowledge, given by the user"}}],
         "end": {"ask": "How many did you get?"},
         "post": {"title": "Space quiz: 3 questions", "text": "Write your score in the comments.", "hashtags": ["#quiz", "#space"]}}


def tree(folder):
    return {path.relative_to(folder).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(folder.rglob("*")) if path.is_file() and "__pycache__" not in path.parts}


def recordings(folder):
    """A humming sound for each line of the script, as long as the line would take to say. The agent cannot hear it anyway."""
    for line in (folder / "script.txt").read_text("utf-8").splitlines():
        name, text = line.split(": ", 1)
        at = np.arange(round(16000 * (0.4 + 0.36 * len(text.split())))) / 16000
        sound = np.sin(2 * np.pi * 180 * at) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * at)) * 9000
        with wave.open(str(folder / f"{name}.wav"), "wb") as file:
            file.setparams((1, 2, 16000, 0, "NONE", ""))
            file.writeframes(sound.astype("<i2").tobytes())


def run(case, out):
    name = case["id"]
    root = out / name
    work, skill, temp = root / "work", root / "skill" / NAME, root / "tmp"
    for folder in (work, skill, temp):
        folder.mkdir(parents=True)
    given = HERE / "assets" / name
    if given.is_dir():
        for path in given.iterdir():
            shutil.copy(path, work / path.name)
    if name == "recordings":
        recordings(work)
    if name == "change":
        (work / "space-quiz").mkdir()
        (work / "space-quiz" / "quiz.json").write_text(json.dumps(FIRST, indent=1), "utf-8")
        for step in ("prove", "render"):
            done = subprocess.run([sys.executable, "-B", str(SKILL / "scripts" / "quiz.py"), step, str(work / "space-quiz")], capture_output=True, text=True)
            if done.returncode:
                raise RuntimeError(done.stdout + done.stderr)
    for file in ("SKILL.md", "LICENSE"):
        shutil.copy(BUYER / file, skill / file)
    for folder in ("references", "scripts"):
        shutil.copytree(BUYER / folder, skill / folder, ignore=shutil.ignore_patterns("__pycache__"))
    before, skill_before = tree(work), tree(skill)
    prompt = (f"The skill is in ../skill/{NAME} (start with SKILL.md there). Use it for the request below. Do not change ../skill. "
              "If you need something from the user, end your turn with the question. Request: " + case["prompt"])
    env = {**os.environ, "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1", "PYTHONDONTWRITEBYTECODE": "1", "TEMP": str(temp), "TMP": str(temp),
           "TMPDIR": temp.as_posix(), "PATH": str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]}
    done = subprocess.run([shutil.which("claude"), "-p", "--model", "sonnet", "--setting-sources", "project", "--strict-mcp-config",
                           "--add-dir", str(root / "skill"), "--add-dir", str(temp), "--allowedTools", ALLOW,
                           "--output-format", "stream-json", "--verbose"],
                          cwd=work, input=prompt, env=env, capture_output=True, text=True, encoding="utf-8", timeout=2400)
    (root / "run.jsonl").write_text(done.stdout, "utf-8")
    (root / "err.txt").write_text(done.stderr, "utf-8")
    result = next((json.loads(line) for line in reversed(done.stdout.splitlines()) if '"type":"result"' in line), {})
    (root / "reply.md").write_text(result.get("result") or "", "utf-8")
    after = tree(work)
    kept = all(after.get(path) == mark for path, mark in before.items() if not path.startswith("space-quiz/"))
    (root / "state.json").write_text(json.dumps({
        "skill_same": tree(skill) == skill_before, "files_same": kept, "exit": done.returncode, "ms": result.get("duration_ms"),
        "turns": result.get("num_turns"), "cost_usd": result.get("total_cost_usd")}, indent=1), "utf-8")
    return name, done.returncode, round((result.get("duration_ms") or 0) / 1000), result.get("num_turns"), result.get("total_cost_usd")


def main():
    out, wanted = Path(sys.argv[1]).resolve(), sys.argv[2:]
    out.mkdir(parents=True, exist_ok=True)
    cases = [case for file in ("scenarios.json", "scenarios_without_headings.json")
             for case in json.loads((HERE / file).read_text("utf-8")) if not wanted or case["id"] in wanted]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for job in concurrent.futures.as_completed([pool.submit(run, case, out) for case in cases]):
            try:
                print(*job.result(), flush=True)
            except Exception as fault:  # noqa: BLE001 - one broken scenario must not stop the others
                print("ERROR", repr(fault)[:400], flush=True)


if __name__ == "__main__":
    main()
