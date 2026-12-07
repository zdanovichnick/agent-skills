# Tests

Open this file when the solution contains a test project (`Microsoft.NET.Test.Sdk` in a `.csproj`). Apply it to test projects only.

<a id="test-1"></a>
## TEST-1 · EF in-memory provider used as a database fake

**Severity:** Medium

- Find `*.cs`, `*.csproj`: `UseInMemoryDatabase|Microsoft\.EntityFrameworkCore\.InMemory`

**Confirm:** the Microsoft EF Core testing documentation calls using the in-memory provider as a database fake "highly discouraged": it supports fewer query types than a relational provider, does not support transactions, does not support raw SQL, and offers no advantage over SQLite in memory. Tests that pass against it can fail against the real database, and the reverse.

**Not a finding:** a test that targets EF Core's own provider behaviour, or a throwaway sample.

**Fix:** the same documentation names SQLite (in-memory mode) as the better fake. A real database engine started per test run (for example in a container) removes the divergence entirely; that second point is this skill's advice, not the documentation's.

<a id="test-2"></a>
## TEST-2 · Real-time waits in tests

**Severity:** Low. Medium when the wait is more than a second or sits in a loop.

- Find `*.cs`: `Thread\.Sleep\(`
- Find `*.cs`: `Task\.Delay\(`

**Confirm:** the hit is in a test project, not in production code. A fixed sleep makes the test slow and, when it is too short for a loaded CI agent, flaky.

**Not a finding:** a deliberate short delay that is the thing under test (a debounce test on a fake clock), or a `Task.Delay` used as a timeout guard inside a `WhenAny`.

**Fix:** control time with `TimeProvider`/`FakeTimeProvider` and advance it; or await the real signal (an event, a `TaskCompletionSource`, a polled condition with a timeout).
