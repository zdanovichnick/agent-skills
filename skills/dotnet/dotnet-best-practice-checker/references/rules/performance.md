# Cheap performance fixes

Low-severity rules with a mechanical fix. They are not a substitute for profiling.

## PERF-1 · `JsonSerializerOptions` created per call

**Severity:** Low. Medium on a hot path.

- Find `*.cs`: `new\s+JsonSerializerOptions\b`

**Confirm:** the construction is inside a method body that runs more than once. Analyzer: CA1869 (cache and reuse `JsonSerializerOptions` instances). Each new instance builds its own metadata cache, so creating one per call repeats that work.

**Not a finding:** a `static readonly` field, a property initializer on a singleton, or a registration through `AddJsonOptions` / `ConfigureHttpJsonOptions`.

**Fix:** a `private static readonly JsonSerializerOptions Options = new() { ... };` and reuse it, or source-generated `JsonSerializerContext`.

## PERF-2 · `Count() > 0` and `Any()` on a collection that knows its length

**Severity:** Low

- Find `*.cs`: `\.Count\(\s*\)`
- Find `*.cs`: `\.Any\(\s*\)`

**Confirm:** read the receiver type.
- `Count() > 0` on an `IEnumerable` or `IQueryable`: use `Any()` (analyzer CA1827: do not use `Count`/`LongCount` when `Any` can be used).
- `Count()` on a `List<T>`, array or other type with a `Count`/`Length` property: use the property (analyzer CA1829).
- `Any()` on an array or `List<T>`: use `Length`/`Count` (analyzer CA1860: avoid using `Enumerable.Any()` extension method).
- A sequence enumerated twice (once for `Any()` then again for the loop) is analyzer CA1851 (possible multiple enumerations); report it when you see it, but this scan does not search for it.

**Not a finding:** `Any()` or `Count()` with a predicate on a query, and `Any()` on an `IQueryable`.

**Fix:** the replacement named above. When the result is both counted and iterated, materialize once.

## PERF-3 · Case-insensitive compare through `ToLower()` / `ToUpper()`

**Severity:** Low

- Find `*.cs`: `\.To(Lower|Upper)(Invariant)?\(\s*\)\s*(==|!=|\.Equals\(|\.Contains\(|\.StartsWith\(|\.EndsWith\()`
- Find `*.cs`: `(==|!=)\s*[\w\.\[\]]+\.To(Lower|Upper)(Invariant)?\(\s*\)`

**Confirm:** the receiver is a `string` in ordinary in-memory code. It allocates two strings per compare. Analyzer: CA1862 (use the `StringComparison` method overloads to perform case-insensitive string comparisons).

**Not a finding, and do not "fix" it:** a call inside an expression tree that EF Core or another LINQ provider translates to SQL (`db.Customers.Where(c => c.Name.ToLower().Contains(term))`). Rewriting it with `StringComparison` may not translate and can throw at runtime. Check the provider's translation before changing it. Report such a hit as "left as is: inside a translated query".

**Fix:** `string.Equals(a, b, StringComparison.OrdinalIgnoreCase)` and `value.Contains(x, StringComparison.OrdinalIgnoreCase)`.
