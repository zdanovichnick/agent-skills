# Async and error handling

Find lines are for the Grep tool (ripgrep syntax). `*.cs` means a glob over C# files; skip `bin/`, `obj/`, `Migrations/` and generated files.

<a id="async-1"></a>
## ASYNC-1 · `async void` outside event handlers

**Severity:** High

- Find `*.cs`: `\basync\s+void\b`

**Confirm:** read the signature. An exception thrown in an `async void` method cannot be caught by the caller and is raised on the thread pool or the synchronization context, where it can end the process.

**Not a finding:**
- An event handler: `(object sender, EventArgs e)` or `(object? sender, SomeEventArgs e)`, wired with `+=` or an `On...` UI hook.
- `async void` in a file under `Migrations/` or generated code.

**Fix:** return `Task` and `await` it at the call site. If the caller is an event handler, keep the handler `async void` and wrap its body in `try`/`catch` that logs.

<a id="async-2"></a>
## ASYNC-2 · Blocking on a Task

**Severity:** High inside a request path, a hosted service or any method that returns `Task`. Low in a console `Main` or one-off startup code, where `async Task Main` is the fix.

- Find `*.cs`: `\.GetAwaiter\(\)\.GetResult\(\)`
- Find `*.cs`: `\.Wait\(\s*\)`
- Find `*.cs`: `Task\.(WaitAll|WaitAny)\(`
- Find `*.cs`: `\.\s*Result\b`

**Confirm:** start with receivers produced by known Task-returning calls or variables already identified as Tasks. Trace the receiver to its declaration before classifying the hit. A custom `Result` property or invocation is a lexical look-alike. Read the control flow to establish whether the Task can still be incomplete.

**Why it matters:** blocking a thread-pool thread on async work starves the pool under load, and deadlocks under a synchronization context (WinForms, WPF, classic ASP.NET).

**Not a finding:**
- `.Result` on a task that has already completed, for example after `await Task.WhenAll(a, b)` followed by `a.Result`.
- A `Result` property on a domain type that is not a Task.

**Fix:** `await` the call and make the callers async up the chain. Related analyzer: CA1849 (call async methods when in an async method), which covers the case where an async overload exists.

<a id="async-3"></a>
## ASYNC-3 · `CancellationToken` not accepted or not forwarded

**Severity:** Medium

- Find `*.cs`: `\b(ToListAsync|ToArrayAsync|FirstOrDefaultAsync|SingleOrDefaultAsync|AnyAsync|CountAsync|SaveChangesAsync|ReadAsStringAsync|SendAsync|GetAsync|ReadAsync|WriteAsync)\s*\(`
- Find `*.cs` (multiline): `\b(Task|ValueTask)\b(?:\s*<[^;{}=]+>)?\s+[A-Za-z_]\w*\s*\(`

**Confirm:** start from actual cancellable I/O. Read the enclosing declaration and call, including multiline parameters, attributes, named arguments, and forwarded request or host tokens. Verify the effective overload accepts a token. Report only an I/O path that can honor cancellation and drops an available token or lacks a caller-to-operation cancellation path.

**Why it matters:** ASP.NET Core binds a `CancellationToken` parameter on an action to `HttpContext.RequestAborted`, so adding the parameter and passing it down stops abandoned work.

**Not a finding:**
- Methods that run to completion by design (a `SaveChangesAsync` inside an unit of work that must not be cancelled half-way).
- Private helpers whose caller already holds the token and passes it elsewhere.
- Middleware `InvokeAsync(HttpContext context)`: the token is `context.RequestAborted`. Check that it is used or forwarded, not that a parameter exists.
- Methods in test projects.
- A method that only awaits an already-running Task it was handed (`await pending`).

**Fix:** add `CancellationToken cancellationToken` as the last parameter (analyzer CA1068: `CancellationToken` parameters must come last) and pass it to every awaited call that accepts one (analyzer CA2016: forward the `CancellationToken` parameter to methods that take one).

<a id="async-4"></a>
## ASYNC-4 · Fire-and-forget Task

**Severity:** Medium

- Find `*.cs`: `(^|[;{}])\s*\(?\s*(?:_\s*=\s*)?[^;\n{}=]*\b([A-Za-z_]\w*Async|Task\s*\.\s*Run)\s*\(`
- Find `*.cs`: `\bTask\s*\.\s*Run\s*\(`

**Confirm:** read the full statement, including parenthesized, chained, conditional-access, or wrapped calls. Verify a Task is discarded, and that its completion and exception are neither observed by a caller nor handed to a component responsible for supervising it. CS4014 is a useful lead where the compiler emits it.

**Not a finding:**
- A Task that is returned, stored, or passed to `Task.WhenAll` later in the method.
- A call on the continuation line of an expression-bodied member (`=>` on the previous line) or of a `return` statement split over lines: the Task is returned.
- A statement that goes on to block (`.Wait()`, `.GetAwaiter().GetResult()`, `.Result`). Report it under ASYNC-2.
- `Task.Run` used to move CPU-bound work off a UI thread in a desktop app.
- A deliberate `_ = ...` with a comment and a `try`/`catch` inside the callee that logs.

**Fix:** `await` it. For background work that must outlive the request, use a hosted service or a channel with a reader, not an unobserved Task on the request thread.

<a id="async-5"></a>
## ASYNC-5 · Async stream ignores cancellation or is consumed synchronously

**Severity:** Medium.

- Find `*.cs`: `\b(IAsyncEnumerable|EnumeratorCancellation|WithCancellation|GetAsyncEnumerator)\b|\bawait\s+foreach\b`

**Confirm:** trace early exit or request cancellation through enumeration and underlying I/O. Look for a caller that has a token but never supplies it, or an iterator that receives one and ignores it. Check how `GetAsyncEnumerator` is disposed, and flag sync-over-async only when it actually occurs. A producer with an existing cancellation or bounded lifetime is not a finding. Missing `ConfigureAwait(false)` is not a default rule; for reusable libraries, consider continuation context only where the library must avoid capturing it and the project policy calls for it.

**Fix:** use `await foreach` or await disposal of a manually acquired enumerator. Pass cancellation to underlying I/O and use `.WithCancellation(token)` and `[EnumeratorCancellation]` where applicable.

<a id="err-1"></a>
## ERR-1 · Empty or swallowing `catch`

**Severity:** High when the body is empty or only a comment. Medium when it logs but continues as if nothing failed and the caller needs to know.

- Find `*.cs` (multiline): `\bcatch\s*(?:\([^)]*\)\s*)?(?:when\s*\([^{}]*\)\s*)?\{(?:\s|//[^\n]*|/\*[\s\S]*?\*/)*\}`
- Find `*.cs`: `\bcatch\b.*\bwhen\b` (inspect the handler for more complex filters)
- Find `*.cs`: `catch\s*\(\s*(System\.)?Exception\b`

**Confirm:** for the second pattern, read the body. Keep it if it neither rethrows, nor logs with the exception object, nor returns a failure the caller handles. Related analyzer: CA1031 (do not catch general exception types).

**Not a finding:**
- `catch (Exception ex)` that logs `ex` and rethrows with `throw;`.
- A top-level handler: middleware, a global exception handler, a background-job loop, `Main`.
- A narrow catch such as `catch (OperationCanceledException) { }` during shutdown.

**Fix:** catch the specific exception you can handle; log with the exception object (`logger.LogError(ex, "...")`); rethrow with `throw;`.

<a id="err-2"></a>
## ERR-2 · `throw ex;` resets the stack trace

**Severity:** Medium

- Find `*.cs`: `\bthrow\s+(ex|e|exc|exception|err|error)\s*;`

**Confirm:** the identifier must be the variable bound in the enclosing `catch`. Analyzer: CA2200 (rethrow to preserve stack details).

**Not a finding:** `throw;`, or `throw new X(..., ex)` which wraps the original as the inner exception.

**Fix:** `throw;`.

<a id="err-3"></a>
## ERR-3 · Reserved or generic exception types thrown

**Severity:** Low

- Find `*.cs`: `throw\s+new\s+(System\.)?(Exception|SystemException|ApplicationException|NullReferenceException|IndexOutOfRangeException)\s*\(`

**Confirm:** the throw is in application code. Analyzer: CA2201 (do not raise reserved exception types). Related: CA2208 (instantiate argument exceptions correctly), for `ArgumentException` whose parameter name does not match a real parameter.

**Not a finding:** a test that throws `new Exception("boom")` as a test double.

**Fix:** throw a specific built-in type (`InvalidOperationException`, `ArgumentException`, `KeyNotFoundException`) or a domain exception. For argument checks use `ArgumentNullException.ThrowIfNull(arg)` and `nameof(arg)`.
