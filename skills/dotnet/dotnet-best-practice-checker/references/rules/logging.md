# Logging

<a id="log-1"></a>
## LOG-1 · Interpolated or concatenated log message template

**Severity:** Medium

- Find `*.cs`: `\.Log(Trace|Debug|Information|Warning|Error|Critical)\(\s*(\$@?"|@\$")`
- Find `*.cs`: `\.Log(Trace|Debug|Information|Warning|Error|Critical)\(\s*"[^"]*"\s*\+`
- Find `*.cs`: `\.Log(Trace|Debug|Information|Warning|Error|Critical)\(\s*string\.Format\(`
- Find `*.cs`: `\.(Verbose|Debug|Information|Warning|Error|Fatal)\(\s*\$"` (Serilog-style static or instance calls)

**Confirm:** the first argument (or the one after the exception) is the message template. When it is built by interpolation or concatenation, the values are flattened into one string: the sink loses the named properties, every distinct message becomes a distinct template, and the string is built even when the level is off. Analyzer: CA2254 (template should be a static expression).

**Not a finding:**
- A static template with named placeholders: `logger.LogInformation("Order {OrderId} created", id)`.
- Interpolation passed to a non-logging method that happens to be named `Error` or `Debug` (a UI toast, a test output helper).

**Fix:** a constant template with PascalCase placeholders and the values as arguments (analyzer CA1727: use PascalCase for named placeholders). For hot paths, `LoggerMessage` source-generated delegates avoid boxing and template parsing (analyzer CA1848: use the LoggerMessage delegates); report that only for code that logs in a tight loop or per request at high volume, and skip it elsewhere.

<a id="log-2"></a>
## LOG-2 · Sensitive value passed to a logger

**Severity:** High when a credential, token or full connection string is logged. Medium for personal data (email, phone, full name, address).

- Find `*.cs`: `(?i)\.(Log\w*|Verbose|Debug|Information|Warning|Error|Fatal)\(.*(password|passwd|secret|token|api_?key|authorization|bearer|connection_?string|ssn)`

**Confirm:** read the whole call. The finding is a **value** that reaches the sink, for example `logger.LogInformation("Payment token {Token}", token)`. A message that only names the thing ("Token refresh failed for {UserId}") is not a finding.

**Not a finding:**
- The word appears in the message text only and no sensitive value is an argument.
- A boolean or length (`{HasToken}`, `{TokenLength}`).
- The logged object is a type whose sensitive properties are excluded from logging by an explicit destructuring policy you can see in the repo.

**Report:** the location and the argument name. Never print the value, even if it appears in a literal.

**Fix:** log an identifier instead of the secret (user id, token id, last four characters), or drop the argument. If a whole request or settings object is logged, log only the fields needed.

<a id="log-3"></a>
## LOG-3 · Unbounded labels or unstable event identities

**Severity:** Medium when there is a concrete operational, cost, or alerting impact.

- Find `*.cs`: `\b(BeginScope|LoggerMessage|EventId|LogInformation|LogWarning)\b`

**Confirm:** check how the sink indexes or promotes the property. A request ID is often useful on a log event but costly as a metric label or indexed grouping key. For an event ID, establish an existing alert, dashboard, or documented convention that relies on stable identities. Mere absence of `EventId` is not a finding.

**Fix:** keep high-cardinality values as event context when needed, keep aggregation labels bounded, and use stable event IDs on paths where consumers depend on them. Redact sensitive identifiers under LOG-2.
