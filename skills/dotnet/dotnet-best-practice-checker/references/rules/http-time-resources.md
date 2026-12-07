# HTTP, time and resources

<a id="http-1"></a>
## HTTP-1 · `new HttpClient()` per call

**Severity:** Medium

- Find `*.cs`: `new\s+HttpClient\s*\(`
- Find `*.cs`: `new\s+HttpClient\s*\{`

**Confirm:** read where the instance lives. A target-typed `new()` assigned to an `HttpClient` field does not match the patterns above; catch it by reading the field declarations in files that already matched.

**Why it matters:** a new `HttpClient` per request opens new connections each time. Under load that exhausts socket addresses (ASP.NET Core documents the resulting `SocketException` under port exhaustion), and a client that is kept forever without a connection lifetime never sees DNS changes.

**Not a finding:**
- A `static readonly` field (or a singleton) holding one `HttpClient` built over a `SocketsHttpHandler` with `PooledConnectionLifetime` set. ASP.NET Core documents this as the alternative to `IHttpClientFactory`.
- A short-lived console tool or test that makes a handful of calls.
- A client created by `IHttpClientFactory` (`AddHttpClient`, a typed client, `CreateClient`).

**Fix:** register a typed or named client with `services.AddHttpClient<TClient>()` and inject it. If the factory is not an option, keep one static `HttpClient` over a `SocketsHttpHandler` with a `PooledConnectionLifetime`.

<a id="http-2"></a>
## HTTP-2 · Certificate validation disabled

**Severity:** High

- Find `*.cs`: `ServerCertificateCustomValidationCallback\s*=`
- Find `*.cs`: `DangerousAcceptAnyServerCertificateValidator`
- Find `*.cs`: `ServicePointManager\.ServerCertificateValidationCallback`
- Find `*.cs`: `RemoteCertificateValidationCallback`
- Find `*.cs`: `CheckCertificateRevocationList\s*=\s*false`

**Confirm:** read the callback. It is a finding when it returns `true` for every certificate (`=> true`, `return true;`, `(_, _, _, _) => true`) or is `DangerousAcceptAnyServerCertificateValidator`. The grep is the check: CA5359 reports a callback that always returns `true` on `ServicePointManager.ServerCertificateValidationCallback`, but it did not report the same lambda on `HttpClientHandler.ServerCertificateCustomValidationCallback` or `DangerousAcceptAnyServerCertificateValidator` in the test runs, so a clean analyzer pass proves nothing here. `CheckCertificateRevocationList = false` is a finding under HTTP-2 at Medium severity (list it in the Medium section under the same ID); CA5399 (`HttpClient` created without enabling `CheckCertificateRevocationList`) is a separate rule that fires on `new HttpClient(handler)`.

**Not a finding:**
- A callback that checks a pinned thumbprint, the chain status or an expected issuer before returning `true`.
- Code that is guarded to a local development host and never reaches production configuration. State the guard you saw; if you cannot see one, report it as `Likely`.

**Fix:** remove the override and trust the certificate properly (install the dev certificate, use `dotnet dev-certs https --trust` locally). If a private CA is needed, add that CA to the trust store or validate against it explicitly instead of accepting everything.

<a id="time-1"></a>
## TIME-1 · `DateTime.Now` / `UtcNow` in logic that needs testing

**Severity:** Low. Medium when the value drives expiry, billing, scheduling or any rule you would want to test across a boundary.

- Find `*.cs`: `\bDateTime(Offset)?\.(Now|UtcNow|Today)\b`

**Confirm:** read the context. The finding is a clock read inside domain or service code where a test cannot control it.

**Not a finding:**
- The one class that adapts the system clock for the rest of the code (`SystemClock`, `ClockAdapter`) and the composition root.
- Logging timestamps, benchmarks and elapsed-time measurements (`Stopwatch` is preferred, but not a defect).
- Test code that builds fixed dates.

**Fix:** inject `TimeProvider` (available from .NET 8) and call `GetUtcNow()`. In tests use `FakeTimeProvider` from the `Microsoft.Extensions.TimeProvider.Testing` package. For projects that target .NET Framework or .NET Standard, the `Microsoft.Bcl.TimeProvider` package supplies `TimeProvider` there.

<a id="res-1"></a>
## RES-1 · `IDisposable` created and never disposed

**Severity:** Medium

- Find `*.cs`: `^\s*(var|[A-Z]\w*)\s+\w+\s*=\s*new\s+(\w+\.)*(SqlConnection|SqliteConnection|NpgsqlConnection|MySqlConnection|SqlCommand|StreamReader|StreamWriter|FileStream|HttpResponseMessage|HttpRequestMessage|SemaphoreSlim|CancellationTokenSource|Timer)\s*\(`

**Confirm:** the pattern starts at the beginning of the declaration, so `using var x = new ...` is not matched. Read the rest of the method for `Dispose()`, `await using`, a `try`/`finally`, or a hand-off. Analyzer: CA2000 (dispose objects before losing scope).

**Not a finding:**
- Ownership passes to someone else: the object is returned, stored in a field that the class disposes, or passed to a constructor that takes ownership.
- Types that hold no unmanaged resource in practice, such as a `MemoryStream`.
- A `static` field or a DI-registered singleton disposed by the container.

**Fix:** `using var x = new ...;` or `await using var x = ...;`. For connections, open late and dispose at the end of the method.

<a id="http-3"></a>
## HTTP-3 · Outbound request budget missing or retry is unsafe

**Severity:** Medium. Raise to High only with evidence of a critical unbounded dependency or duplicate side effects.

- Find `*.cs`: `\b(AddHttpClient|AddStandardResilienceHandler|AddPolicyHandler|Timeout|RetryAsync|TimeoutAsync|SendAsync|PostAsync)\b`

**Confirm:** follow the external call to its effective client registration, per-request token and retry implementation. Check the total budget including retries. A finite client timeout or a bounded parent token can already cover the operation. Retrying a state-changing operation needs documented idempotency or deduplication. Absence of Polly alone is not a finding.

**Fix:** configure a total deadline and per-attempt timeout where appropriate. Use bounded retries on transient failures only when the operation is safe to retry. The standard .NET resilience handler or an equivalent Polly policy can express these constraints. [HTTP resilience guidance](https://learn.microsoft.com/en-us/dotnet/core/resilience/http-resilience)

<a id="res-2"></a>
## RES-2 · Async cleanup dropped or synchronously blocked

**Severity:** Medium.

- Find `*.cs`: `\b(IAsyncDisposable|DisposeAsync|await\s+using)\b`

**Confirm:** establish ownership and identify asynchronous resources before suggesting async cleanup. Check whether `DisposeAsync()` is awaited or returned, or whether the type has a verified synchronous cleanup path. DI-owned objects and synchronous-only resources are outside this rule.

**Fix:** use `await using` for an owned async resource or await cleanup explicitly. Implement `IAsyncDisposable` when the type owns async resources and needs to propagate that cleanup. [Async dispose pattern](https://learn.microsoft.com/en-us/dotnet/standard/garbage-collection/implementing-disposeasync)
