"""Run the behaviour scenarios in fresh headless Claude Code agents: python run_evals.py OUT_FOLDER [scenario ...]

Each agent gets a copy of the buyer files, a work folder with the scenario's screenshots, and the request. Nothing else.
The Python that runs this file must have pillow and fpdf2; the agents use the same Python.
Score the result with check_evals.py OUT_FOLDER.
Set GUIDE_BUYER_FILES to an unpacked buyer ZIP to give the agents those files in place of this source folder.
"""
import concurrent.futures
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent
BUYER = Path(os.environ.get("GUIDE_BUYER_FILES") or SKILL)
# For each scenario: the folder that the agent sees, and its files as {name: (asset folder, asset name)}.
INVITE = ["01-home.png", "02-settings.png", "03-team.png", "04-invite.png", "05-done.png"]


def same(folder, names=None):
    return {name: (folder, name) for name in names or sorted(path.name for path in (HERE / "assets" / folder).iterdir())}


FOLDERS = {"invite": ("invite", same("invite")), "phone": ("address", same("address")), "clean": ("export", same("export")),
           "missing-screen": ("invite", same("invite", [name for name in INVITE if name != "04-invite.png"])),
           "conflict": ("publish", same("publish")), "planted": ("screens", same("planted")),
           "wrong-order": ("shots", {f"Screenshot ({number}).png": ("invite", name) for number, name in zip((4, 2, 5, 1, 3), INVITE)}),
           "change": ("invite", same("invite")), "ukrainian": ("export", same("export")),
           "pictures-only": ("two", same("invite", ["02-settings.png", "03-team.png"])), "no-screenshots": ("reset", {}),
           "near-miss": ("one", same("invite", ["02-settings.png"]))}
SHELL = ["python", "python3", "mkdir", "cp", "ls", "cat", "echo", "pwd", "cd", "find", "grep", "head", "tail", "wc", "which", "test"]
ALLOW = ",".join(["Read", "Glob", "Grep", "Write", "Edit", *[f"Bash({name}:*)" for name in SHELL],
                  *[f"PowerShell({name}:*)" for name in ("python", "Get-ChildItem", "Get-Content", "New-Item")]])
ACCOUNT = [1180, 15, 1420, 43]
MAILS = [[515, 201, 761, 229], [515, 250, 761, 278], [515, 298, 761, 326]]
MAILS_AFTER = [[528, top, 775, bottom] for _, top, _, bottom in MAILS] + [[528, 347, 775, 375]]
# The guide that the "change" scenario starts from.
FIRST = {"title": "Invite a colleague to Harbor Desk", "intro": "Give a colleague their own login.", "before": ["You need the **Owner** role."],
         "cover": {"1": [ACCOUNT], "2": [ACCOUNT, [271, 354, 551, 382]], "3": [ACCOUNT, *MAILS],
                   "4": [ACCOUNT, {"box": [506, 301, 736, 329], "text": "name@example.com"}], "5": [ACCOUNT, *MAILS_AFTER]},
         "steps": [{"title": "Open the settings", "do": "Click **Settings** in the left menu.", "shot": 1, "marks": [[14, 245, 216, 285]]},
                   {"title": "Open the team page", "do": "On the **Team** card, click **Open**.", "shot": 2, "marks": [[670, 229, 738, 268]]},
                   {"title": "Start the invite", "do": "Click **Invite member** at the top right.", "shot": 3, "marks": [[1285, 88, 1412, 127]]},
                   {"title": "Send the invite", "do": "Type the e-mail address {a}. Then click **Send invite** {b}.", "shot": 4,
                    "marks": [[498, 294, 942, 338], [837, 445, 942, 484]]},
                   {"title": "Check that it worked", "do": "Look for **Invite sent**.", "shot": 5, "marks": [[1302, 820, 1410, 870]]}]}


def tree(folder):
    return {path.relative_to(folder).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(folder.rglob("*")) if path.is_file() and "__pycache__" not in path.parts}


def quiet(*arguments):
    done = subprocess.run([sys.executable, str(SKILL / "scripts" / "guide.py"), *map(str, arguments)], capture_output=True, text=True)
    if done.returncode:
        raise RuntimeError(done.stdout + done.stderr)


def run(case, out):
    name = case["id"]
    root = out / name
    work, skill, temp = root / "work", root / "skill" / "screenshot-how-to-guide", root / "tmp"
    for folder in (work, skill, temp):
        folder.mkdir(parents=True)
    target, files = FOLDERS[name]
    (work / target).mkdir()
    for file, (folder, asset) in files.items():
        shutil.copy(HERE / "assets" / folder / asset, work / target / file)
    if name == "change":
        quiet("scan", work / "invite", work / "invite-guide")
        (work / "invite-guide" / "guide.json").write_text(json.dumps(FIRST, indent=1), "utf-8")
        quiet("build", work / "invite-guide")
    for file in ("SKILL.md", "LICENSE"):
        shutil.copy(BUYER / file, skill / file)
    for folder in ("references", "scripts"):
        shutil.copytree(BUYER / folder, skill / folder, ignore=shutil.ignore_patterns("__pycache__"))
    before, skill_before = tree(work / target), tree(skill)
    prompt = ("The skill is in ../skill/screenshot-how-to-guide (start with SKILL.md there). Use it for the request below. Do not change ../skill. "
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
    (root / "state.json").write_text(json.dumps({
        "skill_same": tree(skill) == skill_before, "shots_same": tree(work / target) == before, "exit": done.returncode,
        "ms": result.get("duration_ms"), "turns": result.get("num_turns"), "cost_usd": result.get("total_cost_usd")}, indent=1), "utf-8")
    return name, done.returncode, round((result.get("duration_ms") or 0) / 1000), result.get("num_turns"), result.get("total_cost_usd")


def main():
    out, wanted = Path(sys.argv[1]).resolve(), sys.argv[2:]
    out.mkdir(parents=True, exist_ok=True)
    cases = [case for file in ("scenarios.json", "scenarios_without_headings.json")
             for case in json.loads((HERE / file).read_text("utf-8")) if not wanted or case["id"] in wanted]
    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        for job in concurrent.futures.as_completed([pool.submit(run, case, out) for case in cases]):
            try:
                print(*job.result(), flush=True)
            except Exception as fault:  # one broken scenario must not stop the others
                print("ERROR", repr(fault)[:400], flush=True)


if __name__ == "__main__":
    main()
