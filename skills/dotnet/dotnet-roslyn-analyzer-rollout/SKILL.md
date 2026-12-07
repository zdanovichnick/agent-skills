---
name: dotnet-roslyn-analyzer-rollout
description: Turns on .NET Roslyn analyzers for an existing solution in stages. Sets the analysis mode in Directory.Build.props or the project file, writes .editorconfig severities for the analyzer IDs it cites, runs dotnet build with --no-incremental, and triages each warning into fix now, suppress with a stated reason, or backlog. Reads files and changes nothing until the user approves each write and the build. Use when asked to enable, roll out or tighten .NET analyzers, Roslyn code analysis or AnalysisMode on a .NET solution. Do not use for a best-practice audit of the code (use the checker), IDE style rules, or non-.NET projects.
when_to_use: A .sln, .slnx or .csproj is present and the user wants analyzers switched on, wants a build that reports code-quality warnings, or wants the warnings from an analyzer pass triaged.
license: MIT
metadata:
  version: "0.1.0"
---

# .NET Roslyn Analyzer Rollout

Turns analyzers on for a solution that has them at SDK defaults or off, then works through the warnings they raise. The result has three parts: one mode setting in one file, an `.editorconfig` that names the severity of each cited analyzer ID, and a triage list. Code changes only for the warnings in the fix-now bucket, and only after the user approves that bucket.

## Ground rules

- **Read first, write on approval.** Survey the solution with Read, Grep and Glob only. Each write (`Directory.Build.props`, `.editorconfig`, a project file, a source file) needs a yes from the user. A yes to one write does not cover the next.
- **Build on approval.** `dotnet build` restores packages from the feeds in the repo's config and writes `bin/` and `obj/`. Ask first, as for any write.
- **One mode, one place.** The mode goes in `Directory.Build.props` unless a project file already sets `AnalysisMode` or `AnalysisLevel`. A project-level value wins; report it and ask before changing it.
- **Severity by ID, not by bulk.** Write one `dotnet_diagnostic.<ID>.severity` line per rule. Bulk `dotnet_analyzer_diagnostic.*` entries are not written: the Microsoft page says they are ignored when `AnalysisMode` or `AnalysisLevel` enables all rules, but the rollout probe showed a bulk `none` removing default-on rules under `All` (see `references/editorconfig-severities.md`).
- **Every suppression states a reason.** A suppression without a reason is not a triage result.
- **Security rules are not suppressed on the model's judgment.** EF1002, EF1003, CA5359 and CA5399 are suppressed only on an explicit user decision in the chat.
- **Cite only IDs in `references/analyzer-ids.md`.** Other warnings still go through the same three buckets, but this skill makes no claim about their rules.
- **Keep the record honest.** Anything not run, including a build that fails or a project that does not run analyzers, goes under "Not checked" with the first error line.

## Workflow

1. **Survey (read-only, no dotnet).** Find `*.sln`, `*.slnx` and `*.csproj` under the target folder, skipping `bin/` and `obj/`. Read `Directory.Build.props`, `Directory.Build.targets`, `global.json` and every `.editorconfig`. In each project file, note `TargetFramework(s)`, `AnalysisMode*`, `AnalysisLevel*`, `EnableNETAnalyzers`, `TreatWarningsAsErrors`, `WarningsAsErrors` and `NoWarn`. Note existing `dotnet_diagnostic.*` and `dotnet_analyzer_diagnostic.*` entries; keep them.
2. **Choose the mode.** Use `references/analysis-mode.md`. The default is `Recommended`. A project that is not on .NET 5 or later does not run analyzers unless `EnableNETAnalyzers` is `true`; list it under "Not checked" unless the user wants it changed.
3. **Propose the write set and ask once.** Show the exact `Directory.Build.props` content, the `.editorconfig` block from `references/editorconfig-severities.md`, and every conflict found in step 1. Ask with AskUserQuestion: write these, write nothing, or edit first.
4. **Write on approval.** Merge into existing files; never overwrite them. Write `warning` for each of the 24 IDs in `references/analyzer-ids.md`. Do not add `root = true` to `.editorconfig` unless the user asks, because it stops parent configs from applying.
5. **Build on approval.** Ask before the build. On yes, run the command in `references/build-and-capture.md` once, with `--no-incremental`, and save the full output. A build that fails goes to "Not checked" with the first error line; do not edit project files to make it pass.
6. **Triage.** Deduplicate on file, line, column and ID. For each unique warning, read about 15 lines around it and assign a bucket with `references/triage.md`. Record the reason for every suppression and every backlog entry.
7. **Apply the approved edits.** Make the fix-now code changes and the suppressions the user approved, one bucket at a time. A fix that changes a method's contract is backlog until the user decides it.
8. **Rebuild and compare.** Run the build again with `--no-incremental` and compare the counts before and after. A warning still in the fix-now bucket means the rollout is not finished.
9. **Report** with `references/report-template.md`. List every write, every build, and everything not run.

## Reference index

| File | Read it for |
|---|---|
| `references/analysis-mode.md` | Choosing the mode, `AnalysisLevel`, `AnalysisMode<Category>`, precedence |
| `references/editorconfig-severities.md` | Severity keys, the block to write, precedence, suppression syntax |
| `references/build-and-capture.md` | The build command, why `--no-incremental`, deduplication |
| `references/analyzer-ids.md` | The 24 cited IDs: enabling mode, observed text, companion checker rule |
| `references/triage.md` | The three buckets, the criteria, what goes in each |
| `references/report-template.md` | The report layout |
| `docs/VALIDATION.md` | The recorded fixture run: build output, triage, probe table, what was not tested |

## Not included

Code review and architecture. The best-practice rules that have no analyzer (see the companion checker). IDE and code-style rules (`IDE*`), which need `EnforceCodeStyleInBuild`. Dependency upgrades: NU1903 and similar restore warnings are reported as data, not triaged. Performance measurement. Generated code, which analyzers skip by default.

## Safe use

Each write is confined to the solution the user named, and needs approval first. The build writes `bin/` and `obj/` and contacts the NuGet feeds in the repo's config. No secret values are written to any file or report. Suppression reasons are written as the user approved them, and nothing is sent outside the machine.
