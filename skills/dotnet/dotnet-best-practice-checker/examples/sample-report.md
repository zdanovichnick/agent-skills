# .NET best-practice report: Shop.slnx

**Scanned:** 2026-10-17, 3 projects (1 web, 1 library, 1 test), net10.0 (Api, Tests) and net6.0 (Legacy).
**Rules run:** 30 of 30. **Not checked:** none.
**Method:** I read all 17 source files plus the three `.csproj` files and `appsettings.json`, instead of running every Grep Find line. The solution is under 30 source files. I ran the CFG-1 Find lines over the config, key and certificate files. Analyzer pass: `dotnet build` with `AnalysisMode=All`, filtered to the IDs named in the rule files. PRJ-4 ran as `dotnet list package --vulnerable --include-transitive`. I wrote no source files. The build rewrote `bin/` and `obj/`, which you approved.

## Summary

| Severity | Findings |
|---|---|
| High | 13 |
| Medium | 15 |
| Low | 8 |

Nearly everything is in `OrderService.cs`, which carries SQL injection, N+1 queries, blocking calls and logging problems. Fix the injection paths, the disabled certificate validation and the committed secrets first, then the two vulnerable packages.

## Findings

### High

**ASYNC-1 · `async void` outside event handlers** · `Shop.Api/Services/OrderService.cs:144` · Confirmed
`public async void Reprocess(int orderId)`
Why: an exception in `SaveChangesAsync` cannot be caught by the caller and can end the process.
Fix: return `Task` and await it at the call site.

**ASYNC-2 · Blocking on a Task** · Confirmed
- `OrderService.cs:156` `...SumAsync(o => o.Total).Result`, called from `OrdersController.cs:19`, so it is on the request path.
- `OrderService.cs:161` `email.SendAsync(...).GetAwaiter().GetResult();`
- `OrderService.cs:294` `AuditAsync(order).Wait();`

Why: each one blocks a thread-pool thread on async work.
Fix: make these methods `async Task` and `await` them up to the controller. Analyzer evidence: CA1849 fired only at `:169`, which I dropped (see below). It did not flag these three.

**ERR-1 · Empty or swallowing `catch`** · `OrderService.cs:88` · Confirmed
`catch (Exception) { }` followed by `return false;`
Why: a failed send is reported as `false` with no log and no exception. Analyzer: CA1031 at `OrderService.cs(88,9)`.
Fix: catch the specific exception, log it with `ex`, and return the failure explicitly.

**LOG-2 · Sensitive value passed to a logger** · `OrderService.cs:71` · Confirmed
`logger.LogInformation("Charging with token {Token}", paymentToken);`
Why: the payment token value reaches the log sink. Argument: `paymentToken`.
Fix: drop the argument or log an order id or the last four characters.

**HTTP-2 · Certificate validation disabled** · Confirmed
- `Program.cs:29` `ServerCertificateCustomValidationCallback = (_, _, _, _) => true` on the `PaymentGatewayClient` handler.
- `FeedClient.cs:9` `ServicePointManager.ServerCertificateValidationCallback = (_, _, _, _) => true;` (CA5359 at `(9,67)`). This sets a process-wide callback.
- `FeedClient.cs:12` `DangerousAcceptAnyServerCertificateValidator`

Why: any certificate is accepted, including for payment calls. I saw no development-only guard.
Fix: remove the overrides and trust the dev certificate with `dotnet dev-certs https --trust`.

**CFG-1 · Secret committed in config** · `Shop.Api/appsettings.json:4` and `:8` · Confirmed
`ConnectionStrings:Reporting` (embedded `Password=***`) and `Payments:ApiKey` (`***`).
Why: the values are non-empty and not in the placeholder list. They look fake, but they have the shape of real credentials. Values present, redacted.
Fix: move them to user secrets or environment variables and rotate them if they are real. `Smtp:Password` (empty), `Telemetry:Token` (`#{...}#`) and `Jwt:Secret` (`${...}`) are placeholders and were dropped.

**CFG-1 · Private key committed** · `Shop.Api/certs/dev.key` (BEGIN/END PRIVATE KEY markers found) · Likely
Why: the latest commit is "track certs", which suggests the file is tracked. My `git ls-files` check was blocked, so I did not confirm it. If it is tracked, it is in the history.
Fix: untrack it, add it to `.gitignore`, and regenerate the key.

**EF-1 · Raw SQL built by interpolation or concatenation** · Confirmed
- `OrderService.cs:209` `FromSqlRaw($"... Name = '{name}'")`. It is reachable from `OrdersController.Search` (`:25`). Analyzer: EF1002 at `(209,14)`.
- `OrderService.cs:215-216` `var sql = "..." + address + "..."; FromSqlRaw(sql)`. No analyzer flagged it, which the rule file predicts.

Why: user input ends up inside the SQL text.
Fix: use `FromSql($"... {name}")` or `FromSqlRaw("... {0}", name)`.

**EF-1 · Raw SQL by concatenation, origin not visible** · Likely
- `OrderService.cs:202` `command.CommandText = "... Name = '" + name + "'"` (CA2100 at `(202,9)`)
- `OrderService.cs:282` `new SqliteCommand("..." + name + "...")` (CA2100 at `(282,29)`)
- `OrderService.cs:287` `ExecuteSqlRawAsync("DELETE ... '" + name + "'")` (EF1003 at `(287,21)`)

Why: the SQL text is built from a parameter. No caller in the repo passes request input to these methods, so I could not trace it.
Fix: parameterize them. A trace of the callers would settle the severity.

**EF-2 · Database query inside a loop (N+1)** · `OrderService.cs:27-36` · Confirmed
`foreach (var id in orderIds) { ... FirstOrDefaultAsync ... FirstOrDefaultAsync }`
Why: two round trips per id, over a caller-supplied collection.
Fix: fetch with `Where(o => ids.Contains(o.Id))` and a join, then loop in memory.

**EF-2 · Query inside `Select`** · `OrderService.cs:43` · Likely
`orders.Select(o => db.OrderLines.Count(l => l.OrderId == o.Id)).ToList()`
Why: one `COUNT` query per order in a list. The size of the list depends on the caller.
Fix: run one grouped query: `GroupBy(l => l.OrderId)` filtered by the ids.

**PRJ-1 · Target framework out of support** · `Shop.Legacy/Shop.Legacy.csproj:4` · Confirmed
`<TargetFramework>net6.0</TargetFramework>`
Why: .NET 6 went out of support on 2024-11-12.
Fix: move to net10.0 (LTS), then build and test. The support table is dated 2026-10-17, so confirm against Microsoft's policy page.

**PRJ-4 · Known-vulnerable packages** · Confirmed, copied from `dotnet list package --vulnerable --include-transitive`
- `Shop.Api`: `Newtonsoft.Json` 12.0.3 (requested and resolved), High, https://github.com/advisories/GHSA-5crp-9r3c-p9vr
- `Shop.Api` and `Shop.Tests`: `SQLitePCLRaw.lib.e_sqlite3` 2.1.11 (transitive), High, https://github.com/advisories/GHSA-2m69-gcr7-jv3q
- `Shop.Legacy`: no vulnerable packages.

Fix: for Newtonsoft.Json, move `Shop.Api` to a fixed version (`Shop.Legacy` and `Shop.Tests` already use 13.0.3). For the transitive package, add a direct reference at the fixed version the advisory names.

### Medium

**ASYNC-3 · `CancellationToken` not accepted or forwarded** · Confirmed
- `OrdersController.cs:11` `Get(int customerId)`
- `OrderService.cs:14` `GetOrdersAsync`
- `OrderService.cs:164` `SumPairAsync`
- `InventoryService.cs:7` and `:13` `GetStockAsync` and `ReserveAsync`
- `IEmailSender.SendAsync`, which `OrderService.cs:85` calls even though a token is in scope.

Why: abandoned requests keep running. Skipped: `DrainAsync` (only awaits a task it was handed) and the middleware.
Fix: add `CancellationToken cancellationToken` as the last parameter and forward it.

**ASYNC-4 · Fire-and-forget Task** · Confirmed
- `OrderService.cs:74` `email.SendAsync(...)` is not awaited (CS4014 at `(74,9)`).
- `OrderService.cs:176` `Task.Run(() => AuditAsync(order));` in a non-async method.

Why: failures from either call go unobserved.
Fix: `await` the first. Route the second through a hosted service or channel.

**ERR-2 · `throw ex;` resets the stack trace** · `OrderService.cs:105` · Confirmed
`throw ex;`
Why: the stack trace is lost. Analyzer: CA2200 at `(105,13)`.
Fix: `throw;`.

**LOG-1 · Interpolated or concatenated log template** · Confirmed
- `OrderService.cs:69` `LogInformation($"Order {order.Id} ...")` (CA2254 at `(69,31)`)
- `OrderService.cs:276` `LogWarning("Failed for " + order.Id)` (CA2254 at `(276,27)`)
- `OrderService.cs:277` `LogError(string.Format(...))` (CA2254 at `(277,25)`)

Why: the sink loses the named properties.
Fix: use a constant template with `{OrderId}` and pass the value as an argument.

**HTTP-1 · `new HttpClient()` per call** · `ShippingQuoteService.cs:8` · Confirmed
`using var client = new HttpClient(handler);`
Why: a new connection pool on every call, in a singleton service.
Fix: register a typed client with `AddHttpClient<T>()`.

**HTTP-2 · Certificate revocation check disabled** · `ShippingQuoteService.cs:7` · Confirmed
`new HttpClientHandler { CheckCertificateRevocationList = false }`
Why: revoked certificates are accepted. Analyzer: CA5399 at `ShippingQuoteService.cs(8,28)`.
Fix: remove the property setting.

**TIME-1 · `DateTime.UtcNow` in testable logic** · `OrderService.cs:64` and `:79` · Confirmed
`ExpiresAt = DateTime.UtcNow.AddDays(30)`, `order.ExpiresAt < DateTime.UtcNow`
Why: expiry logic cannot be tested across the boundary. `:63` has the same pattern.
Fix: inject `TimeProvider`.

**RES-1 · `IDisposable` never disposed** · `OrderService.cs:181` · Confirmed
`var connection = new SqliteConnection(connectionString);`
Why: the connection is never disposed. Analyzer: CA2000 at `(181,26)`.
Fix: `using var connection = ...`.

**DI-1 · `BuildServiceProvider()` during registration** · `Program.cs:32` · Confirmed
`var bootstrap = builder.Services.BuildServiceProvider();`
Why: it builds a second container with second copies of the singletons. Analyzer: ASP0000 at `(32,17)`.
Fix: log through `app.Logger` after `builder.Build()`.

**DI-2 · Service locator inside application classes** · `ReportBuilder.cs:7` and `:11` · Confirmed
`ReportBuilder(IServiceProvider services)` calls `services.GetRequiredService<ShopDbContext>()`.
Why: a singleton resolves a scoped `DbContext` from the root provider, which hides the dependency.
Fix: inject `IServiceScopeFactory` and create a scope per call.

**DI-3 · Scope and build validation off** · `Program.cs:10-11` · Confirmed
`ValidateScopes = false; ValidateOnBuild = false;`
Why: the override hides the singleton-holds-scoped problem in `ReportBuilder`.
Fix: delete both lines.

**EF-3 · Materialize first, filter after** · Confirmed
- `OrderService.cs:48` `db.Orders.ToList().Where(...)`
- `OrderService.cs:290` `db.Orders.AsEnumerable().Where(...)`

Why: the whole table is pulled into memory before filtering.
Fix: move the `Where` before `ToListAsync()`.

**PRJ-3 · Same package at different major versions** · Confirmed
`Newtonsoft.Json` is 12.0.3 in `Shop.Api` (`Shop.Api.csproj:11`) and 13.0.3 in `Shop.Legacy` and `Shop.Tests`. There is no `Directory.Packages.props`.
Fix: use central package management and pin one version.

**TEST-1 · EF in-memory provider as a database fake** · `Shop.Tests.csproj:14`, `OrderServiceTests.cs:12` · Confirmed
Why: the in-memory provider does not support transactions or raw SQL, and `OrderService` uses raw SQL.
Fix: use SQLite in-memory.

**TEST-2 · Real-time wait in a test** · `OrderServiceTests.cs:30` · Confirmed
`Thread.Sleep(2500);`
Why: it adds 2.5 seconds to the run and can be flaky.
Fix: use `FakeTimeProvider` and advance it.

### Low

**ERR-3 · Generic exception thrown** · `OrderService.cs:138` · Confirmed
`throw new Exception("Order not found");` (CA2201 at `(138,19)`)
Fix: use `KeyNotFoundException` or a domain exception.

**CFG-1 · AWS-style key literal** · `PaymentGatewayClient.cs:5` · Likely
`private const string BackupKey = "AKIA***"`
Why: it matches the AKIA pattern, but it looks like AWS's published example key. If it is a real key, it is High.
Fix: remove the constant. Nothing uses the key except `.Length`.

**EF-4 · Read-only queries tracked** · Confirmed
`OrderService.cs:16`, `:99`, `:216`, `:230` have no `AsNoTracking()`.
Fix: add `AsNoTracking()`.

**PERF-1 · `JsonSerializerOptions` created per call** · `OrderService.cs:235` · Confirmed
Why: a new options instance on every call. Analyzer: CA1869 at `(235,23)`.
Fix: use the existing `SharedOptions`.

**PERF-2 · `Count()` and `Any()` on collections that know their length** · `OrderService.cs:241`, `:243`, `:245` · Confirmed
Analyzers: CA1827 at `(241,59)`, CA1829 at `(243,52)`, CA1860 at `(245,38)`.
Fix: use `Any()`, `.Count` and `.Length` respectively.

**PERF-3 · Case-insensitive compare via `ToLower()`** · `OrderService.cs:247` · Confirmed
Why: it allocates two strings per compare. Analyzer: CA1862 at `(247,49)`.
Fix: use `string.Equals(a, b, StringComparison.OrdinalIgnoreCase)`. The hit at `:250` is left as is: it is inside a translated EF query.

**PRJ-2 · Nullable reference types not enforced** · `Shop.Legacy.csproj` and `ReportBuilder.cs:1` · Confirmed
Why: Legacy has no `<Nullable>`, and `ReportBuilder.cs` has `#nullable disable`.
Fix: enable nullable in both.

**PRJ-3 · Floating package version** · `Shop.Legacy.csproj:9` · Confirmed
`Humanizer.Core Version="2.*"`
Fix: pin an exact version.

## Checked and clean

None. Every rule produced at least one finding.

## Not checked

Nothing was skipped. Two limits apply. The `git ls-files` check for `dev.key` was blocked, so its tracked status is unconfirmed. EF-1's origin trace stopped at method parameters, because no caller in the repo passes request input to them.

## Hits dropped as not findings

About 20 hits were dropped. Examples:
- `OrderSyncWorker.cs:21` `async void OnTicked`: an event handler wired with `+=`.
- `OrderService.cs:169` `first.Result` after `Task.WhenAll`: already complete. It also carried the CA1849 hit.
- `OrderService.cs:75` `_ = NotifyWarehouseAsync(order)`: commented as deliberate, and the callee catches and logs.
- `ExchangeRateService.cs:14` certificate callback: it checks a pinned thumbprint. Its static `HttpClient` with `PooledConnectionLifetime` is also not a finding.
- CA1031 at `ExceptionMiddleware.cs:11`: a top-level handler that logs. The CA1031 hit at `OrderService.cs:260` also logs `ex` in a fire-and-forget callee.
