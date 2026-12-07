# Async and error handling

Find lines are for the Grep tool (ripgrep syntax). `*.cs` means a glob over C# files; skip `bin/`, `obj/`, `Migrations/` and generated files.

## ASYNC-1 · `async void` outside event handlers

**Severity:** High

- Find `*.cs`: `\basync\s+void\b`

**Confirm:** read the signature. An exception thrown in an `async void` method cannot be caught by the caller and is raised on the thread pool or the synchronization context, where it can end the process.

**Not a finding:**
- An event handler: `(object sender, EventArgs e)` or `(object? sender, SomeEventArgs e)`, wired with `+=` or an `On...` UI hook.
- `async void` in a file under `Migrations/` or generated code.

**Fix:** return `Task` and `await` it at the call site. If the caller is an event handler, keep the handler `async void` and wrap its body in `try`/`catch` that logs.

## ASYNC-2 · Blocking on a Task

**Severity:** High inside a request path, a hosted service or any method that returns `Task`. Low in a console `Main` or one-off startup code, where `async Task Main` is the fix.

- Find `*.cs`: `\.GetAwaiter\(\)\.GetResult\(\)`
- Find `*.cs`: `\.Wait\(\s*\)`
- Find `*.cs`: `Task\.(WaitAll|WaitAny)\(`
- Find `*.cs`: `\.Result\b[^(A-Za-z]`

**Confirm:** the receiver must be a `Task`, `Task<T>` or `ValueTask<T>`. `.Result` also matches properties of other types (`response.Result`, a custom `Result` property); read the declaration.

**Why it matters:** blocking a thread-pool thread on async work starves the pool under load, and deadlocks under a synchronization context (WinForms, WPF, classic ASP.NET).

**Not a finding:**
- `.Result` on a task that has already completed, for example after `await Task.WhenAll(a, b)` followed by `a.Result`.
- A `Result` property on a domain type that is not a Task.

**Fix:** `await` the call and make the callers async up the chain. Related analyzer: CA1849 (call async methods when in an async method), which covers the case where an async overload exists.

## ASYNC-3 · `CancellationToken` not accepted or not forwarded

**Severity:** Medium

- Find `*.cs`: `\b(Task|ValueTask)(<.+?>)?\s+\w+\s*\(` (every method that returns a Task, including nested generics such as `Task<List<Order>>`)
- Find `*.cs`: `\b(Task|ValueTask)(<.+?>)?\s+\w+\s*\([^)]*CancellationToken` (the ones that already take a token)
- Find `*.cs`: `(ToListAsync|ToArrayAsync|FirstOrDefaultAsync|SingleOrDefaultAsync|AnyAsync|CountAsync|SaveChangesAsync|ReadAsStringAsync)\(\s*\)`

**Confirm:** subtract the second list from the first (same file and line); what remains is a method with no token. A parameter list wrapped over several lines shows up as a false candidate, so read the signature. A controller action or a service method on a request path that takes no token cannot be cancelled when the client disconnects. For the last Find line, check whether a token is in scope at that call; if one is, the call should pass it.

**Why it matters:** ASP.NET Core binds a `CancellationToken` parameter on an action to `HttpContext.RequestAborted`, so adding the parameter and passing it down stops abandoned work.

**Not a finding:**
- Methods that run to completion by design (a `SaveChangesAsync` inside an unit of work that must not be cancelled half-way).
- Private helpers whose caller already holds the token and passes it elsewhere.
- Middleware `InvokeAsync(HttpContext context)`: the token is `context.RequestAborted`. Check that it is used or forwarded, not that a parameter exists.
- Methods in test projects.
- A method that only awaits an already-running Task it was handed (`await pending`).

**Fix:** add `CancellationToken cancellationToken` as the last parameter (analyzer CA1068: `CancellationToken` parameters must come last) and pass it to every awaited call that accepts one (analyzer CA2016: forward the `CancellationToken` parameter to methods that take one).

## ASYNC-4 · Fire-and-forget Task

**Severity:** Medium

- Find `*.cs`: `^\s*[A-Za-z_][\w\.<>]*Async\(`
- Find `*.cs`: `^\s*_\s*=\s*[^;]*Async\(`
- Find `*.cs`: `Task\.Run\(`

**Confirm:** the first pattern matches a statement that starts with a call to an `...Async` method, so there is no `await`, `return` or assignment. Check that the Task is not stored or returned further down. An unobserved Task swallows its exception. The compiler warning CS4014 (call not awaited) appears in a normal build for a call like this inside an `async` method; it does not appear for `Task.Run(...)` in a non-async method.

**Not a finding:**
- A Task that is returned, stored, or passed to `Task.WhenAll` later in the method.
- A call on the continuation line of an expression-bodied member (`=>` on the previous line) or of a `return` statement split over lines: the Task is returned.
- A statement that goes on to block (`.Wait()`, `.GetAwaiter().GetResult()`, `.Result`). Report it under ASYNC-2.
- `Task.Run` used to move CPU-bound work off a UI thread in a desktop app.
- A deliberate `_ = ...` with a comment and a `try`/`catch` inside the callee that logs.

**Fix:** `await` it. For background work that must outlive the request, use a hosted service or a channel with a reader, not an unobserved Task on the request thread.

## ERR-1 · Empty or swallowing `catch`

**Severity:** High when the body is empty or only a comment. Medium when it logs but continues as if nothing failed and the caller needs to know.

- Find `*.cs` (multiline): `catch\s*(\([^)]*\))?\s*\{\s*(//[^\n]*)?\s*\}`
- Find `*.cs`: `catch\s*\(\s*(System\.)?Exception\b`

**Confirm:** for the second pattern, read the body. Keep it if it neither rethrows, nor logs with the exception object, nor returns a failure the caller handles. Related analyzer: CA1031 (do not catch general exception types).

**Not a finding:**
- `catch (Exception ex)` that logs `ex` and rethrows with `throw;`.
- A top-level handler: middleware, a global exception handler, a background-job loop, `Main`.
- A narrow catch such as `catch (OperationCanceledException) { }` during shutdown.

**Fix:** catch the specific exception you can handle; log with the exception object (`logger.LogError(ex, "...")`); rethrow with `throw;`.

## ERR-2 · `throw ex;` resets the stack trace

**Severity:** Medium

- Find `*.cs`: `\bthrow\s+(ex|e|exc|exception|err|error)\s*;`

**Confirm:** the identifier must be the variable bound in the enclosing `catch`. Analyzer: CA2200 (rethrow to preserve stack details).

**Not a finding:** `throw;`, or `throw new X(..., ex)` which wraps the original as the inner exception.

**Fix:** `throw;`.

## ERR-3 · Reserved or generic exception types thrown

**Severity:** Low

- Find `*.cs`: `throw\s+new\s+(System\.)?(Exception|SystemException|ApplicationException|NullReferenceException|IndexOutOfRangeException)\s*\(`

**Confirm:** the throw is in application code. Analyzer: CA2201 (do not raise reserved exception types). Related: CA2208 (instantiate argument exceptions correctly), for `ArgumentException` whose parameter name does not match a real parameter.

**Not a finding:** a test that throws `new Exception("boom")` as a test double.

**Fix:** throw a specific built-in type (`InvalidOperationException`, `ArgumentException`, `KeyNotFoundException`) or a domain exception. For argument checks use `ArgumentNullException.ThrowIfNull(arg)` and `nameof(arg)`.
