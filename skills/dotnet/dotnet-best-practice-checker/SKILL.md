---
name: dotnet-best-practice-checker
description: Checks a .NET codebase against 30 concrete best-practice rules (async, error handling, logging, HttpClient, DI, secrets in config, EF Core, project hygiene, tests) and writes a severity-ranked report with file:line evidence and a fix for each finding. Reads code only and changes nothing. Use when asked to check, audit or lint a .NET or C# project, or to find what a reviewer would flag. Do not use for layering or architecture review, performance profiling, new feature work, single-snippet questions, or non-.NET code.
when_to_use: A .sln, .slnx or .csproj is present and the user asks for a best-practice check, a code-quality pass, a pre-review sweep, or "what is wrong with this codebase". Skip when the question is about one snippet or about how the solution is layered.
license: MIT
metadata:
  version: "1.0.0"
---

# .NET Best Practice Checker

A text-based scan of C# code, project files and config for 30 named rules. Every rule has a search pattern, a way to confirm the hit in context, a fix, and a list of cases that are not findings. The output is a report; nothing is edited.

## Ground rules

- **Read-only.** Edit nothing until the user has seen the report and asks for fixes.
- **A search hit is a lead, not a finding.** Open the code (about 15 lines around the hit) before reporting it. Drop every hit that matches the rule's "Not a finding" list.
- **Evidence is `path:line` plus the one or two lines of code.** Never print a secret value: give the key name, the location and `***`.
- **Say what was not checked.** A rule counts as checked only if its Find step ran. List the rest under "Not checked", with the reason.
- **Cite only analyzer IDs that appear in the rule files.** Do not add IDs from memory.
- **No semantic analysis.** The scan sees text, not types or runtime configuration. When a verdict depends on something unseen (the caller, an environment variable, the DI lifetime), mark the finding `Likely` and say what would settle it.

## Workflow

1. **Scope.** Find `*.sln`, `*.slnx` and `*.csproj` under the target folder (the working directory unless the user names another). Search each project folder, not the drive root. Skip `bin/`, `obj/`, `Migrations/`, `node_modules/`, `.git/`, `TestResults/`, `*.g.cs`, `*.Designer.cs` and `*.generated.cs`.
2. **Classify each project** from its `.csproj`: web or app (`Microsoft.NET.Sdk.Web`, `OutputType` Exe), library, or test (`Microsoft.NET.Test.Sdk`). Note the target frameworks. Several rules differ by project kind.
3. **Pick rule files** from the routing table below. Open only the files that apply to what the projects contain.
4. **Scan.** Run each rule's Find lines with the Grep tool, scoped to the project folders. On a solution with fewer than about 30 source files you may read the files instead of running every Find line, but always run the CFG-1 Find lines: they cover config, key and certificate files that a read of the `.cs` files skips. Say in the Method line which you did. If one rule matches more than 25 lines, read the first 10, then report the rest as "N more matches of the same pattern in `<files>`, not reviewed".
5. **Confirm.** Read the code around each hit. Apply "Confirm" and "Not a finding". Keep a hit only if it survives both.
6. **Analyzer pass (optional).** Only if the user agrees, because a build writes `bin/` and `obj/`. Follow `references/analyzer-pass.md`. It adds compiler and analyzer evidence for some rules; it is never required.
7. **Report** using `references/report-template.md`.
8. **Offer fixes.** If asked, fix one rule at a time, build, run the tests, and show the diff before moving on.

## Which rule files to open

| The project has | Open |
|---|---|
| Any C# | `references/rules/async-and-errors.md`, `references/rules/logging.md`, `references/rules/http-time-resources.md`, `references/rules/performance.md` |
| ASP.NET Core, a generic host, or `Microsoft.Extensions.DependencyInjection` | `references/rules/di-and-config.md` |
| Any `appsettings*.json`, `.env`, compose file or connection string | `references/rules/di-and-config.md` (rule CFG-1) |
| `Microsoft.EntityFrameworkCore*` or `DbContext` | `references/rules/ef-core.md` |
| Any `.csproj` | `references/rules/project-hygiene.md` (and `references/support-policy.md` for target frameworks) |
| A test project | `references/rules/tests.md` |

## Rule index

| ID | Rule | Severity |
|---|---|---|
| ASYNC-1 | `async void` outside event handlers | High |
| ASYNC-2 | Blocking on a Task (`.Result`, `.Wait()`, `.GetAwaiter().GetResult()`) | High |
| ASYNC-3 | `CancellationToken` not accepted or not forwarded | Medium |
| ASYNC-4 | Fire-and-forget Task | Medium |
| ERR-1 | Empty or swallowing `catch` | High |
| ERR-2 | `throw ex;` resets the stack trace | Medium |
| ERR-3 | Reserved or generic exception types thrown | Low |
| LOG-1 | Interpolated or concatenated log message template | Medium |
| LOG-2 | Sensitive value passed to a logger | High |
| HTTP-1 | `new HttpClient()` per call | Medium |
| HTTP-2 | Certificate validation disabled | High |
| TIME-1 | `DateTime.Now`/`UtcNow` in logic that needs testing | Low |
| RES-1 | `IDisposable` created and never disposed | Medium |
| DI-1 | `BuildServiceProvider()` during registration | Medium |
| DI-2 | Service locator inside application classes | Medium |
| DI-3 | Scope or build validation switched off | Medium |
| CFG-1 | Secret committed in config or code | High |
| EF-1 | Raw SQL built by interpolation or concatenation | High |
| EF-2 | Database query inside a loop (N+1) | High |
| EF-3 | Materialize first, filter after | Medium |
| EF-4 | Read-only queries tracked | Low |
| PERF-1 | `JsonSerializerOptions` created per call | Low |
| PERF-2 | `Count() > 0`, `Any()` on a collection with a length | Low |
| PERF-3 | Case-insensitive compare through `ToLower()`/`ToUpper()` | Low |
| PRJ-1 | Target framework out of support or about to be | High / Low |
| PRJ-2 | Nullable reference types and warnings not enforced | Low |
| PRJ-3 | Floating or inconsistent package versions | Low |
| PRJ-4 | Known-vulnerable packages | High |
| TEST-1 | EF in-memory provider used as a database fake | Medium |
| TEST-2 | Real-time waits in tests | Low |

Severity means: **High** is a likely production bug, security exposure or data-loss path. **Medium** is a reliability or maintainability risk that shows up under load or change. **Low** is hygiene. A rule file may move one finding up or down with a stated reason.

## Not flagged on purpose

- `ConfigureAwait(false)` missing in an ASP.NET Core app (CA2007 matters for libraries that run under a synchronization context, not for ASP.NET Core apps).
- `catch (Exception)` that logs and rethrows, or that sits at a process boundary (controller filter, background job loop, `Main`).
- `.Result` on a Task that is already complete (after `await Task.WhenAll(...)`).
- Anything under `Migrations/` or generated files.

## Safe use

The scan itself is read-only and makes no network calls: it uses the Grep and Read tools only. Two optional steps run `dotnet`, so ask first: the analyzer pass (`dotnet build` restores packages from the NuGet feeds in the repo's config and writes `bin/` and `obj/`) and PRJ-4's `dotnet list package --vulnerable`, which queries the same feeds for vulnerability data. The skill sends no repository content anywhere.

## Not included

Layering, dependency direction and architecture review. Security audit beyond the code-level rules above. Performance measurement. Roslyn-based semantic analysis. Anything outside `.NET`.
