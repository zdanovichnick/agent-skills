# Build and capture

## Command

Run from the folder that holds the solution, after the user approves the build:

```
dotnet build <solution> --no-incremental -nologo -v q
```

Save the full output to a log file outside the repository (the scratch folder, or a path the user names). Read the log, not the console, when triaging.

- `--no-incremental` is required. In the rollout probe, a second build with no source changes printed no CA warnings (`out-incr.txt`); the cause was not inspected. Every triage build uses `--no-incremental`.
- `-nologo -v q` keep the output to the diagnostics. Warnings print in quiet mode.
- Do not add `-p:AnalysisMode=...`. The mode comes from `Directory.Build.props` (see `analysis-mode.md`). A command-line value would hide a project-file setting and make the report wrong.

## Duplicate lines

Each warning prints twice: once inline and once in the closing summary. The inline line has the form:

```
<path>(<line>,<col>): warning <ID>: <message> [<project path>]
```

Deduplicate on path, line, column and ID before counting. Count each unique position once. The NU1903 lines from restore are not analyzer output; keep them out of the analyzer count and report them as data.

A pipeline that keeps only the file name, as the rollout's check did, is safe only when no two files in the solution share a file name. A real solution must dedupe on the full path.

## Several target frameworks

A project with more than one `TargetFrameworks` entry runs its analyzers once per framework, so one source line can warn more than once. Deduplicate on path, line, column and ID, not on the framework.

## Build failures

If the build fails, the compiler error is the finding for this run. Record the first error line under "Not checked", with the project and file it names. Do not edit project files to make the build pass. Triage the warnings that did print, and say that the list is partial.

## Restore

`dotnet build` restores packages first. Restore needs the NuGet feeds in the repo's config. A restore that cannot reach them fails with NU-codes. Record the first line under "Not checked".

## Counts

Report two numbers for each run: unique analyzer warnings for the 24 cited IDs, and unique warnings for all other IDs. Keep them separate so the mode's effect on other rules is visible.
