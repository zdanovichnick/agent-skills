# Dependency injection and configuration

<a id="di-1"></a>
## DI-1 · `BuildServiceProvider()` during registration

**Severity:** Medium

- Find `*.cs`: `\.BuildServiceProvider\s*\(`

**Confirm:** the call is in service-registration code (`Program.cs`, `Startup.cs`, an `AddXxx(this IServiceCollection ...)` extension). Building a second provider creates a second copy of every singleton, so a singleton resolved from it is not the instance the app uses. Analyzer: ASP0000 (do not call `IServiceCollection.BuildServiceProvider` in `ConfigureServices`).

**Not a finding:**
- A test that builds a small container on purpose.
- A console tool that builds its one provider at the end of `Main`.

**Fix:** register the dependency with a factory (`services.AddSingleton<T>(sp => ...)`) or use the options pattern with `IOptions<T>` / `PostConfigure`. If you need a service while configuring another, resolve it inside the factory delegate.

<a id="di-2"></a>
## DI-2 · Service locator inside application classes

**Severity:** Medium

- Find `*.cs`: `\b(GetRequiredService|GetService)\s*(<|\()`
- Find `*.cs`: `\bIServiceProvider\b`

**Confirm:** read which class holds the `IServiceProvider`. A domain or application class that pulls its dependencies out of the provider hides them from the constructor, from tests, and from container validation.

**Not a finding:**
- The composition root (`Program.cs`, registration extensions).
- A factory class whose job is to create instances by runtime key.
- A hosted service or background loop that calls `CreateScope()` / `CreateAsyncScope()` to resolve scoped services per iteration.
- Middleware `InvokeAsync` taking scoped services as parameters is constructor-style injection, not a locator.

**Fix:** take the dependency in the constructor. If a singleton needs a scoped service, inject `IServiceScopeFactory` and create a scope per operation.

<a id="di-3"></a>
## DI-3 · Scope or build validation switched off

**Severity:** Medium when set unconditionally. Low when it applies only to one non-production environment you can see.

- Find `*.cs`: `ValidateScopes\s*=\s*false`
- Find `*.cs`: `ValidateOnBuild\s*=\s*false`

**Confirm:** ASP.NET Core enables both `ValidateScopes` and `ValidateOnBuild` by default in the Development environment and leaves them off elsewhere. Turning them off in Development hides captive dependencies (a scoped service resolved from the root scope or held by a singleton) and missing registrations until the code path runs.

**Not a finding:** a documented, temporary override with the reason stated next to it, limited to one test host.

**Fix:** delete the override. If it was added to silence an error, the error is the finding: fix the lifetime mismatch (usually a singleton holding a scoped service such as a `DbContext`).

<a id="cfg-1"></a>
## CFG-1 · Credential in config or key files

**Severity:** High for a value that looks real. Low for a local-development value that is plainly a placeholder.

- Find `appsettings*.json`: `(?i)"[^"]*(password|pwd|secret|api_?key|access_?key|private_?key|token)[^"]*"\s*:\s*"[^"]{4,}"`
- Find `appsettings*.json`, `*.config`, `*.env`, `.env*`, `docker-compose*.yml` by filename only: `(?i)(password|pwd)\s*=\s*[^;"'\s]{3,}`
- Find `*.json`, `*.yml`, `*.yaml` by filename only: `AKIA[0-9A-Z]{16}`
- Find `*.json`, `*.pem`, `*.key` by filename only: `-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----`

**Confirm:** read the value but never repeat it. Treat as a finding when the value is non-empty and not obviously a placeholder.

**Not a finding:**
- Empty values, `changeme`, `<your-key-here>`, `${ENV_VAR}`, `#{Token}#` (a pipeline substitution token), or a reference to a secret store.
- `Integrated Security=true` or `Authentication=Active Directory ...` connection strings without a password.
- Test fixtures with obviously fake values inside a test project.

Use filename-only search for every pattern. Review C# credential literals under SEC-1.

**Report:** key name, file, line, and "value present, redacted". Distinguish a tracked file from a credential confirmed present in committed history. Tracking alone does not establish that the current value was committed.

**Fix:** move the value into user secrets for local development or a managed secret provider for production. Rotate a credential that may have been exposed. Keep the config key with a placeholder or provider reference so the setting stays documented.
