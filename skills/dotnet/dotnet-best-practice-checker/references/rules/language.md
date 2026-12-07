# Nullability and construction

<a id="null-1"></a>

<a id="null-1"></a>
## NULL-1 · Null suppression hides a reachable null

**Severity:** Medium.

- Find `*.cs`: `\b\w+!\s*(\.|\[|[,;)])`
- Find `*.cs`: `\)!\s*(\.|\[|[,;)])`

**Confirm:** trace the suppressed value to its declaration and look for an actual null path, for example a nullable query result dereferenced after suppression. Check nullable context, annotations, and guards. A suppression can be legitimate where framework initialization or a validated invariant is established elsewhere.

**Fix:** handle the missing value, adjust the contract, or express the invariant through a guard or a nullability annotation. Keep targeted suppression when it expresses a documented invariant. [Nullable reference types](https://learn.microsoft.com/en-us/dotnet/csharp/nullable-references)

<a id="null-2"></a>

<a id="null-2"></a>
## NULL-2 · Public argument used without boundary validation

**Severity:** Medium.

- Find `*.cs`: `\b(public|protected)\b`

**Confirm:** prioritize reusable public APIs that dereference or store a non-null parameter received from callers. Establish where validation happens. A public method with framework validation, an explicit nullable contract, or a downstream guard that preserves the parameter contract does not qualify. An equivalent manual guard already satisfies the rule.

**Fix:** use `ArgumentNullException.ThrowIfNull(value)` on supported targets, or the equivalent explicit guard. A caller needs the correct parameter name and a failure before partial state changes. [CA1062](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca1062)

<a id="lang-1"></a>

<a id="lang-1"></a>
## LANG-1 · Construction leaves a required invariant unset

**Severity:** Medium.

- Find `*.cs`: `\b(get;\s*(init|set);|required\s+|class\s+\w+\s*\()`

**Confirm:** identify a domain or request value that must be provided and a normal construction path that can omit it. Inspect constructors, initialization, serializers, and model validators. With primary constructors, check whether both a captured parameter and a member store the same mutable state. Check the effective language version before proposing syntax.

**Fix:** prefer a validating constructor for runtime invariants. When callers genuinely need an object initializer, consider `required` on C# 11+ along with validation at runtime boundaries. Avoid flagging primary constructors or suggesting collection expressions purely as style preferences. Keep deliberate serializer defaults and generated DTOs. [Required members](https://learn.microsoft.com/en-us/dotnet/csharp/language-reference/keywords/required)
