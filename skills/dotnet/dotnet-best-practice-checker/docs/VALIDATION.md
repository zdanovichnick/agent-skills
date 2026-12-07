# Validation

<a id="version-120"></a>
## Version 1.2.0

The [search fixture](../examples/scanner-smoke.cs) contains a Task result, a domain `Result` property, a wrapped cancellation signature, discarded async work, a filtered catch with a block comment, and guarded and suppressed null paths.

From the repository root, run `python -m unittest discover -s tests -p test_dotnet_best_practice_checker.py -v`. The check exercises the documented expressions with ripgrep on the fixture, then expands it to two directories and more than 30 source files to exercise the large search path. The index check validates rule IDs and links. Open the fixture by itself for a manual self-test of the confirmation step. The domain property and guarded input are comparison cases that should not be reported as faults.

These checks cover package structure and candidate discovery. They do not measure an agent's finding accuracy, reproduce an Agensi delivery session, or estimate false-positive rates in production projects. The historical results below belong to the earlier 30-rule edition.

## Historical 1.0.0 validation

Only checks that were executed are marked PASS. Everything else is listed under "Not tested".

**Environment:** Windows 11, Claude Code 2.1.301, .NET SDK 10.0.402 (8.0.425 also installed), model `sonnet` for the agent runs. Date: 2026-10-17.

## Package structure

| Check | Result |
|---|---|
| Rule index in `SKILL.md` lists 30 rules | PASS (30 rows) |
| Every indexed ID has a `## <ID>` section in `references/rules/`, and no section is unindexed | PASS (30 sections, ID lists identical under `diff`) |
| Every `- Find` line is a valid ripgrep pattern | PASS: 65 of 65 ran under ripgrep with no pattern errors |
| Each Find line matches the code shape it was written for | PASS on the fixture: each of the 65 returned at least one hit. The fixture plants those shapes, so this shows the patterns work, not how often they fire on real code |
| Analyzer IDs cited by the rules appear in real `dotnet build` output | PASS for 24 IDs: ASP0000, CA1031, CA1068, CA1727, CA1827, CA1829, CA1848, CA1849, CA1851, CA1860, CA1862, CA1869, CA2000, CA2016, CA2100, CA2200, CA2201, CA2208, CA2254, CA5359, CA5399, CS4014, EF1002, EF1003. Command: `dotnet build <sln> -p:AnalysisMode=All --no-incremental -nologo -v q`. `--no-incremental` is required: a second build without it printed no CA warnings |
| `dotnet list <sln> package --vulnerable --include-transitive` runs and exits 0 | PASS (it restores first and queries api.nuget.org) |

What the analyzer pass does not cover is stated in `references/analyzer-pass.md`: no analyzer fired for `async void`, EF-2, EF-3, EF-4, LOG-2, HTTP-1, TIME-1, DI-2, DI-3, CFG-1, TEST-1 or TEST-2, and CA1031 reported a bare `catch` and `catch (Exception)` but not an empty `catch (IOException) { }`.

## Zip packages

| Check | Result |
|---|---|
| Two layouts built: `SKILL.md` at the archive root, and everything under one `dotnet-best-practice-checker/` folder. Both hold the same 16 files with forward-slash names | PASS |
| Extracting either zip gives a tree identical to the source under `diff -r` | PASS |
| Rebuilding the root-layout zip from the same files gives the same SHA-256 (fixed timestamps) | PASS |
| The package contains no home paths, usernames, key material or credentials (text scan) | PASS |
| The root-layout zip extracted into a project's `.claude/skills/dotnet-best-practice-checker/` loads in Claude Code 2.1.301: the model loaded the skill and reported its index lists 30 rules and that CFG-1 is in `references/rules/di-and-config.md` | PASS |

## Agent runs on the fixture

**Fixture.** A synthetic solution I wrote: 3 projects (net10.0 web API, net6.0 library, net10.0 tests), 18 tracked C# files (one under `Migrations/`), config, and a committed `certs/dev.key` holding fake key markers. I planted 48 true findings across the 30 rules and 22 look-alike decoys that the rules say not to report (an event-handler `async void`, `.Result` after `Task.WhenAll`, a pinned-thumbprint certificate callback, and so on). The answer key is mine and is incomplete: some extra hits the runs reported were legitimate and are not in it.

**Setup for every run.** `claude -p` from the fixture folder, `CLAUDE_CODE_DISABLE_CLAUDE_MDS=1`, `--setting-sources project`, external tool servers disabled, tools limited to Skill, Read, Grep, Glob (plus Bash in runs 2 to 4), `--model sonnet`. The skill was copied into `.claude/skills/` of the fixture.

| Run | Skill text | Bash | True positives | Decoys reported | Turns / time / reported cost |
|---|---|---|---|---|---|
| 1 | first draft | no | 48 of 48 | 0 of 22 | 39 / 88 s / $0.31 |
| 2 | after run-1 fixes | yes | 47 of 48 (missed `certs/dev.key`) | 0 of 22 | 34 / 92 s / $0.33 |
| 3 | after run-2 fixes | yes | 48 of 48 | 0 of 22 | 38 / 97 s / $0.33 |
| 4 | current except the summary-count rule | yes, analyzer pass and PRJ-4 approved in the prompt | 48 of 48 (see below) | 0 of 22 | 37 / 129 s / $0.41 |

How to read the table:

- **The skill was tuned on this fixture.** Runs 1 to 3 each led to a text change (invented sub-IDs such as `HTTP-2b`, the missed key file, an instruction the model openly skipped). Run 4 is the first run on near-final text. There is no held-out fixture, so these numbers are not precision or recall claims for real projects.
- **Run 4 scored 47 of 48 by script and 48 of 48 by reading.** The scorer matches `file:line`; the report listed `Shop.Api/certs/dev.key` without a line number. I read the report and counted it as found.
- **"Decoys reported 0" was read in context.** The scorer flagged two decoy locations in run 4; both were the report saying it dropped them (`OrderService.cs:169` after `Task.WhenAll`, and `OrderService.cs:250` inside a translated EF query).
- **The models mostly read files rather than running every Find line.** The skill allows that on solutions under about 30 source files and requires the Method line to say so. Run 4 used 3 Grep calls and 21 Reads. The 65 Find lines were checked by the harness above, not by these runs.
- **Analyzer evidence was used in run 4.** 15 of its 36 finding blocks cite an analyzer ID, and it reported that CA1849 fired only on the already-complete `.Result` decoy, not on the three real blocking calls.
- **PRJ-4 ran in run 4** and copied two advisories (Newtonsoft.Json 12.0.3 and a transitive SQLitePCLRaw package) from the tool output without rating them.
- **Run 4's Summary table said 14 High; the report has 13 High headings.** The count in `examples/sample-report.md` was corrected by hand, and that is the only edit to the report text besides dropping the closing chat line. A rule telling the model to fill the table last by counting headings was added to `references/report-template.md` after run 4 and has not been run.
- **Run 4 could not confirm that `dev.key` is tracked.** My tool allowlist matched `git ls-files` but the model ran `git -C <dir> ls-files`, so the call was blocked. The report said so under "Not checked" instead of guessing.
- **Without approval the model did not run `dotnet`.** Runs 2 and 3 listed the analyzer pass and PRJ-4 under "Not checked", which is the intended "ask first" behavior.

## Not tested

- Real projects. The false-positive rate on code I did not write is unknown.
- Solutions larger than about 30 source files, where Grep is the main path and the "more than 25 matches" cap applies.
- Any host other than Claude Code 2.1.301, and any model other than Sonnet.
- Linux and macOS. Everything above ran on Windows.
- The analyzer pass on an SDK other than 10.0.402, and PRJ-4 with no network.
- The effect of the summary-count rule added after run 4.
- Applying fixes. The skill's fix workflow (one rule at a time, build, test, show the diff) was not run.
- Agensi's automated scan and delivery.
