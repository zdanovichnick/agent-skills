---
name: dotnet-best-practice-checker
description: Review a .NET or C# solution for code-quality, reliability, security and EF Core pitfalls. Use for a read-only best-practice check, a pre-release review, or a severity-ranked audit with file and line evidence. Supports focused security and performance reviews. Use a dedicated tool for architecture reviews, profiling, or penetration testing.
license: MIT
metadata:
  version: "1.2.0"
---

# .NET Best Practice Checker

Scan C# source and project settings, verify candidates in context, and write a report. The catalog contains 44 rules. Apply rules that fit the project's framework, project type, and selected review scope.

## Workflow

1. **Scope.** Resolve the requested solution, project, or folder. Use project references to include dependencies only when requested. Pick applicable project types and effective target frameworks from project files and inherited settings. Skip generated code, build outputs, migrations, and vendor directories. Use paths relative to the scan root and preserve filename case.
2. **Select and prioritize.** Use the index below. Run applicable High-severity rules first, then Medium, then Low. For a focused security review, start with CFG-1, SEC-1–3, HTTP-2, EF-1, EF-7, LOG-2, and PRJ-4. For a performance deep dive, add PERF-4, EF-5, and EF-6 after the normal review. Treat those three as opt-in and explain their prerequisites. Record rules excluded by scope, tool availability, or incomplete evidence.
3. **Search.** Follow [search and sampling](references/search-and-sampling.md). On a small project you can read every source file, but still run the CFG-1 searches over configuration and sensitive filenames. On large projects batch independent searches by project and rule family. Review findings from different projects and call shapes before spending the whole sample on duplicates.
4. **Confirm.** Open each sampled candidate, inspect declarations and relevant project configuration, and apply its exclusions. Keep a finding only when there is contextual evidence. Mark it `Confirmed` when the rule's conditions are established, or `Likely` with the specific evidence still needed. A search hit alone does not justify either label. Never copy credential values, even in snippets, analyzer output, JSON, or proposed fixes.
5. **Run optional checks.** Ask before running [build or style diagnostics](references/analyzer-pass.md) or a [NuGet advisory audit](references/rules/project-hygiene.md#prj-4). They may contact project feeds and write generated files. For PRJ-1, check the public [Microsoft support policy](references/support-policy.md) with no project files or identifiers in the request. If that source is unavailable, label a dated snapshot as such and report unverified support status under coverage limits.
6. **Report.** Follow the [report template](references/report-template.md). Include up to five prioritized fixes, confidence counts, evidence and coverage. Include a JSON appendix when asked. If the user asks for a fix plan, return proposed changes for the highest-impact findings. Apply changes only when requested.

## Rule index

| Rule | Trigger | Default severity |
| --- | --- | --- |
| [ASYNC-1](references/rules/async-and-errors.md#async-1) | `async void` outside an event handler | High |
| [ASYNC-2](references/rules/async-and-errors.md#async-2) | Blocking on a Task | High |
| [ASYNC-3](references/rules/async-and-errors.md#async-3) | Cancellation token missing or dropped | Medium |
| [ASYNC-4](references/rules/async-and-errors.md#async-4) | Unobserved Task | Medium |
| [ASYNC-5](references/rules/async-and-errors.md#async-5) | Async stream ignores cancellation or is consumed synchronously | Medium |
| [ERR-1](references/rules/async-and-errors.md#err-1) | Empty or swallowing catch | High |
| [ERR-2](references/rules/async-and-errors.md#err-2) | Rethrow loses the stack trace | Medium |
| [ERR-3](references/rules/async-and-errors.md#err-3) | Reserved or generic exception thrown | Low |
| [NULL-1](references/rules/language.md#null-1) | Null-forgiving operator masks a reachable null | Medium |
| [NULL-2](references/rules/language.md#null-2) | Public API lacks a guard for a non-null argument | Medium |
| [LANG-1](references/rules/language.md#lang-1) | Caller can omit a required invariant during construction | Medium |
| [LOG-1](references/rules/logging.md#log-1) | Dynamic log message template | Medium |
| [LOG-2](references/rules/logging.md#log-2) | Sensitive value passed to a logger | High |
| [LOG-3](references/rules/logging.md#log-3) | Unbounded label or unstable event taxonomy | Medium |
| [HTTP-1](references/rules/http-time-resources.md#http-1) | `new HttpClient()` per call | Medium |
| [HTTP-2](references/rules/http-time-resources.md#http-2) | Certificate validation disabled | High |
| [HTTP-3](references/rules/http-time-resources.md#http-3) | External request budget missing or retry is unsafe | Medium |
| [TIME-1](references/rules/http-time-resources.md#time-1) | Wall-clock call in logic that needs deterministic tests | Low |
| [RES-1](references/rules/http-time-resources.md#res-1) | Owned disposable is never disposed | Medium |
| [RES-2](references/rules/http-time-resources.md#res-2) | Async cleanup is dropped or synchronously blocked | Medium |
| [DI-1](references/rules/di-and-config.md#di-1) | `BuildServiceProvider()` during registration | Medium |
| [DI-2](references/rules/di-and-config.md#di-2) | Service locator in application classes | Medium |
| [DI-3](references/rules/di-and-config.md#di-3) | DI validation switched off | Medium |
| [CFG-1](references/rules/di-and-config.md#cfg-1) | Secret checked into config, environment files, or key files | High |
| [SEC-1](references/rules/security.md#sec-1) | Credential literal or embedded key in C# source | High |
| [SEC-2](references/rules/security.md#sec-2) | Weak hash or insecure randomness in a security decision | High |
| [SEC-3](references/rules/security.md#sec-3) | Cookie-authenticated MVC form mutation lacks antiforgery validation | High |
| [EF-1](references/rules/ef-core.md#ef-1) | Raw SQL constructed from externally controlled values | High |
| [EF-2](references/rules/ef-core.md#ef-2) | Database query in a loop | High |
| [EF-3](references/rules/ef-core.md#ef-3) | Materialize before filtering | Medium |
| [EF-4](references/rules/ef-core.md#ef-4) | Read-only entities tracked | Low |
| [EF-5](references/rules/ef-core.md#ef-5) | Sibling collection includes multiply rows | Medium · opt-in |
| [EF-6](references/rules/ef-core.md#ef-6) | Uniform bulk change loads and tracks entities unnecessarily | Low · opt-in |
| [EF-7](references/rules/ef-core.md#ef-7) | Global filter disabled without equivalent scoping | High |
| [PERF-1](references/rules/performance.md#perf-1) | Recreate `JsonSerializerOptions` per call | Low |
| [PERF-2](references/rules/performance.md#perf-2) | Enumerate to test existence or size unnecessarily | Low |
| [PERF-3](references/rules/performance.md#perf-3) | Case-insensitive comparison allocates via case conversion | Low |
| [PERF-4](references/rules/performance.md#perf-4) | Repeated string allocations in a busy path | Low · opt-in |
| [PRJ-1](references/rules/project-hygiene.md#prj-1) | Unsupported target or support ending soon | High / Low |
| [PRJ-2](references/rules/project-hygiene.md#prj-2) | Nullable reference checks routinely disabled | Low |
| [PRJ-3](references/rules/project-hygiene.md#prj-3) | Floating or inconsistent dependency versions | Low |
| [PRJ-4](references/rules/project-hygiene.md#prj-4) | Known package advisory | Advisory severity |
| [TEST-1](references/rules/tests.md#test-1) | EF in-memory database used to verify relational behavior | Medium |
| [TEST-2](references/rules/tests.md#test-2) | Real-time wait in tests | Low |

## Apply the rules in context

- Open DI rules for projects that resolve or register services, EF rules for EF Core, and test rules for test projects. A config file or key directory can make CFG-1 applicable even without DI. Inspect the resolved `Directory.Build.props`, central package settings, and scoped `.editorconfig` where they affect the result.
- Missing `ConfigureAwait(false)` in ASP.NET Core, style-only primary constructor or collection-expression preferences, and routine use of `IDisposable` for synchronous resources are outside the default rules.
- Use the [smoke fixture](examples/scanner-smoke.cs) with the [validation record](docs/VALIDATION.md#version-120) when asked to self-test. Report what actually ran and keep fixture observations separate from findings in the user's project.
