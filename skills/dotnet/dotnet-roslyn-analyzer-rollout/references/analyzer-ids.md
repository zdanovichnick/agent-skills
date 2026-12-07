# Cited analyzer IDs

The 24 IDs this skill writes to `.editorconfig`. The list matches the analyzer evidence table in the companion checker (`dotnet-best-practice-checker`, `references/analyzer-pass.md`). The checker maps each ID to a rule.

"Enabled by" says what happens without this skill's explicit line, from the rollout probe: explicit `-p:AnalysisMode=None`, `Default`, `Recommended` and `All` builds of the test fixture, with no `.editorconfig`. "always" means it printed under `None` and `Default` alike.

Message text is copied from the rollout fixture's build output. Triage reads the message from the real build, not from this table.

| ID | Checker rule | Enabled by | Printed message (rollout fixture, abridged at …) |
|---|---|---|---|
| ASP0000 | DI-1 | always (ASP.NET analyzer) | Calling 'BuildServiceProvider' from application code results in an additional copy of singleton services being created… |
| CA1031 | ERR-1 | `All` only | Modify 'SafeParse' to catch a more specific allowed exception type, or rethrow the exception |
| CA1068 | ASYNC-3 | `Recommended` | Method '…' should take CancellationToken as the last parameter |
| CA1727 | LOG-1 | `Recommended` | Use PascalCase for named placeholders in the logging message template |
| CA1827 | PERF-2 | not observed in this fixture | (not captured; the checker's own run reports it under `All`) |
| CA1829 | PERF-2 | `Recommended` | Use the "Count" property instead of Enumerable.Count() |
| CA1848 | LOG-1 | `Recommended` | For improved performance, use the LoggerMessage delegates instead of calling '…' |
| CA1849 | ASYNC-2 | `All` only | 'File.ReadAllText(string)' synchronously blocks. Await 'File.ReadAllTextAsync(string, CancellationToken)' instead. |
| CA1851 | PERF-2 | `All` only | Possible multiple enumerations of 'IEnumerable' collection… |
| CA1860 | PERF-2 | `Recommended` | Prefer comparing 'Count' to 0 rather than using 'Any()'… |
| CA1862 | PERF-3 | `Recommended` | Prefer using 'string.Equals(string, StringComparison)' to perform a case-insensitive comparison… |
| CA1869 | PERF-1 | `Recommended` | Avoid creating a new 'JsonSerializerOptions' instance for every serialization operation… |
| CA2000 | RES-1 | `All` only | Call System.IDisposable.Dispose on object created by '…' before all references to it are out of scope |
| CA2016 | ASYNC-3 | `Recommended` | Forward the 'ct' parameter to the 'Delay' method or pass in 'CancellationToken.None' explicitly… |
| CA2100 | EF-1 | not observed in this fixture | (not captured; the checker's own run reports it on `CommandText`, not on `FromSqlRaw`) |
| CA2200 | ERR-2 | `Default`, `Recommended`, `All` (not under explicit `None`) | Re-throwing caught exception changes stack information |
| CA2201 | ERR-3 | `Recommended` | Exception type System.Exception is not sufficiently specific |
| CA2208 | ERR-3 | `Recommended` | Method … passes '…' as the paramName argument to a ArgumentNullException constructor… |
| CA2254 | LOG-1 | `Recommended` | The logging message template should not vary between calls to '…' |
| CA5359 | HTTP-2 | `Recommended` | The ServerCertificateValidationCallback is set to a function that accepts any server certificate… |
| CA5399 | HTTP-2 | `All` only | HttpClient is created without enabling CheckCertificateRevocationList |
| CS4014 | ASYNC-4 | always (compiler warning, not an analyzer) | Because this call is not awaited, execution of the current method continues before the call is completed… |
| EF1002 | EF-1 | always (EF Core analyzer; needs the EF Core package) | Method 'FromSqlRaw' inserts interpolated strings directly into the SQL, without any protection against SQL injection… |
| EF1003 | EF-1 | always (EF Core analyzer; needs the EF Core package) | Method 'FromSqlRaw' inserts concatenated strings directly into the SQL, without any protection against SQL injection… |

## Notes per ID

- **ASP0000.** Fires on `BuildServiceProvider()` called during registration. Fix by resolving through the host or `IServiceCollection` parameters, not by suppressing.
- **CA1031.** Fires on a bare `catch` and on `catch (Exception)`. The companion checker's run (`analyzer-pass.md`) reports that it did not fire on a narrow empty `catch (IOException) { }`, which the text search covers instead. Often a legitimate boundary; see the suppression rules in `editorconfig-severities.md`.
- **CA1849.** Fires on a synchronous file read inside an `async` method. The companion checker's run also reported it on a `.Result` read after `await Task.WhenAll(...)`, where the task is already complete; read the code before treating it as a blocking call.
- **CA2016.** A `Task.Delay` without the token. Forwarding the token changes cancellation behavior, so decide with the user before changing it.
- **CA2200.** `throw ex;` style. Fix with `throw;`, which keeps the stack trace.
- **CA2208.** The `paramName` must be a real parameter name with the same casing. The fix is usually a name change, not a suppression.
- **CA5359 and CA5399.** Certificate validation off. Security. Only suppressed on the user's explicit decision. The companion checker's run reported CA5359 only on `ServicePointManager.ServerCertificateValidationCallback`, not on the `HttpClientHandler` callback or `DangerousAcceptAnyServerCertificateValidator`. Search for those patterns separately.
- **CS4014.** An unawaited call. Awaiting it may change the method's contract (for example a method named `StartBackgroundAsync` that must return early). Such a fix is backlog until the user decides.
- **EF1002 and EF1003.** Interpolated or concatenated SQL in `FromSqlRaw`. The fix is `FromSql` with an interpolated string, or a parameter array. Whether the interpolated form is parameterized was not checked against a database in the rollout run. Security: fix now.
- **CA2100.** The companion checker's EF-1 rule cites it. The rollout fixture did not produce it, so this skill does not claim it catches `FromSqlRaw`.
- **CA1827.** Not observed in the rollout fixture in any mode. The checker's run reports it under `All`.

## Not in this list

NU1903 and other restore advisories are not analyzer output. IDE style rules (`IDE*`) are not analyzer output for this skill. Any other warning the build prints goes through the triage buckets, but this skill cites no rule for it.
