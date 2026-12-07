# Analyzer pass (optional)

Adds compiler and Roslyn-analyzer evidence for some rules. It is never required, and a clean pass does not clear a rule: several rules have no analyzer, and some analyzers miss the forms the text search finds.

## Before you run it

Ask the user first. The build restores packages from the NuGet feeds in the repo's config, and writes `bin/` and `obj/` under every project. If the build fails, record the pass under "Not checked" with the first error line. Do not edit project files to make it build.

## Command

Run from the folder that holds the solution (use the `.sln` or `.slnx` you found in step 1, or the single `.csproj`):

```
dotnet build <solution> -p:AnalysisMode=All --no-incremental -nologo -v q
```

- `-p:AnalysisMode=All` turns on every built-in .NET analyzer rule as a warning. It does not change the project files.
- `--no-incremental` is required. In a test run, a second build with no source changes printed zero analyzer warnings because the compiler step was skipped.
- Each warning can appear twice in the console output (inline and in the closing summary). Deduplicate on file, line, column and ID.

## Filter

`AnalysisMode=All` is noisy: on the small test solution it raised 144 distinct warnings, and 42 of them came from the IDs in the table below. The rest were rules this skill does not use (for example CA2007, CA1515, CA1062, CA1002, CA1305, CA1707, CA1311, CA1304, CA2234, CA1822, CA1716, CA2227). Report only the IDs in this table, and attach each to the rule it supports.

| Rule | Analyzer IDs |
|---|---|
| ASYNC-2 | CA1849 |
| ASYNC-3 | CA1068, CA2016 |
| ASYNC-4 | CS4014 |
| ERR-1 | CA1031 |
| ERR-2 | CA2200 |
| ERR-3 | CA2201, CA2208 |
| LOG-1 | CA2254, CA1848, CA1727 |
| HTTP-2 | CA5359, CA5399 |
| RES-1 | CA2000 |
| DI-1 | ASP0000 |
| EF-1 | EF1002, EF1003, CA2100 |
| PERF-1 | CA1869 |
| PERF-2 | CA1827, CA1829, CA1860, CA1851 |
| PERF-3 | CA1862 |

Record the exact command, exit result, and the filtered warning IDs and count. Preserve diagnostic wording where useful, with credential values and private path details redacted. Do not report mapped warnings as confirmed without reviewing their code context.

## What a hit means, and what silence means

- A hit gives you the compiler's own `file(line,col)`. Still read the code: CA1031 also fired on a top-level exception-middleware handler and on a handler that logs, both of which the rule files treat as not-a-finding, and CA1849 also fired on `.Result` read after `await Task.WhenAll(...)`, which ASYNC-2 treats as not-a-finding.
- Silence proves nothing for: ASYNC-1, ASYNC-4 when the call is outside an `async` method, LOG-2, HTTP-1, TIME-1, DI-2, DI-3, CFG-1, EF-2, EF-3, EF-4, TEST-1 and TEST-2. No analyzer in the test runs reported these.
- ERR-1: CA1031 reported `catch (Exception)` and a bare `catch`, but not an empty `catch (IOException) { }`. The text search finds the narrow empty catch.
- HTTP-2: CA5359 reported the always-true callback on `ServicePointManager.ServerCertificateValidationCallback` only. It did not report the `HttpClientHandler.ServerCertificateCustomValidationCallback` lambda or `DangerousAcceptAnyServerCertificateValidator`. The text search is the check.
- EF-1: EF1002 and EF1003 report interpolated and concatenated strings passed straight to `FromSqlRaw` and `ExecuteSqlRaw`, and CA2100 reports `CommandText` and command constructors. None reported a query string built in a variable and passed in later. The text search covers that form.
- NU1903 and similar package warnings in the build output are advisory data for PRJ-4. Quote them only if PRJ-4 did not run, and say they come from the build, not from `dotnet list package --vulnerable`.

## Report line

Keep .NET CLI style diagnostics separate from analyzers. With approval, run `dotnet format style <solution-or-project> --verify-no-changes --no-restore` against an already restored workspace. Read the scoped `.editorconfig`. If prerequisites are missing, report the pass as skipped. Use the diagnostics as style evidence rather than elevating them to reliability or security findings. [dotnet format](https://learn.microsoft.com/en-us/dotnet/core/tools/dotnet-format)

| Analyzer outcome | How to report it |
| --- | --- |
| Warning with matching source evidence | Cite the ID and location with the corresponding rule. |
| Warning covered by a rule exclusion | Record it under excluded candidates. |
| No matching warning | Continue the source review. Filters, rule settings, full-solution scope, and analyzer limitations can prevent a warning. |
| Compiler or restore errors | Record the exact command and failure. Review relevant source manually. |
