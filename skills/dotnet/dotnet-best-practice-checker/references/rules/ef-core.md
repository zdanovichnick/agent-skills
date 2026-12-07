# EF Core

Open this file only when the solution references `Microsoft.EntityFrameworkCore*` or has a `DbContext`.

## EF-1 · Raw SQL built by interpolation or concatenation

**Severity:** High

- Find `*.cs`: `(FromSqlRaw|ExecuteSqlRaw|ExecuteSqlRawAsync|SqlQueryRaw)\s*\(\s*(\$|@\$|string\.Format\(|@?"[^"]*"\s*\+)`
- Find `*.cs`: `(FromSqlRaw|ExecuteSqlRaw|ExecuteSqlRawAsync|SqlQueryRaw)\s*\(\s*[a-z_]\w*\s*[,)]` (a variable is passed; trace how it was built)
- Find `*.cs`: `new\s+(Sql|Npgsql|MySql|Sqlite)Command\s*\(\s*(\$|@\$|@?"[^"]*"\s*\+)`
- Find `*.cs`: `CommandText\s*=\s*(\$|@\$|@?"[^"]*"\s*\+)`
- Find `*.cs`: `\b(Query|QueryAsync|Execute|ExecuteAsync)(<[^>]+>)?\s*\(\s*\$"` (Dapper-style calls)

**Confirm:** the Microsoft EF Core documentation states that `FromSql` and `FromSqlInterpolated` always send interpolated values as separate SQL parameters and are safe against SQL injection, while `FromSqlRaw` can be vulnerable when a value is concatenated or interpolated into the SQL text. A finding is a user-influenced value that ends up inside the SQL text. Trace the value to its origin: request input, a header, a file, a database column that came from a user.

**Analyzers:** EF1002 (interpolated string passed to `FromSqlRaw`/`ExecuteSqlRaw`) and EF1003 (concatenated string) come from the EF Core analyzers and appear in a normal build. CA2100 (review SQL queries for security vulnerabilities) covers `CommandText` and `SqlCommand`-style constructors. None of them flags a variable built elsewhere (`var sql = "..." + x; FromSqlRaw(sql)`), which is why the second Find line exists.

**Not a finding:**
- `FromSql($"... {id}")` and `FromSqlInterpolated($"... {id}")`: the interpolation becomes parameters.
- `FromSqlRaw` with a constant string and `SqlParameter` arguments.
- An interpolated identifier (table or column name) taken from a fixed allow-list or `nameof(...)`. Report it as Low and say the allow-list is what makes it safe.

**Fix:** use `FromSql`/`ExecuteSql` with an interpolated string, or `FromSqlRaw` with a constant string plus `SqlParameter`s. For dynamic identifiers, map the input to a fixed allow-list before it touches the SQL.

## EF-2 · Database query inside a loop (N+1)

**Severity:** High when the loop runs over a request-sized or unbounded collection. Medium when the collection is a fixed small constant.

- Find `*.cs` (multiline): `(foreach|for|while)\s*\([^)]*\)\s*\{[^{}]*\b(FirstOrDefaultAsync|FirstAsync|SingleOrDefaultAsync|SingleAsync|FindAsync|ToListAsync|AnyAsync|CountAsync|SaveChangesAsync)\b`
- Find `*.cs`: `\.Select\(\s*\w+\s*=>[^;]*\b(_?(db|context|ctx|dbContext))\.`

**Confirm:** the first pattern only catches loops whose database call appears before any nested brace. In files that use a `DbContext`, also read every loop by eye. The finding is one round trip per iteration where a single query with `Contains`, a join or `Include` would do. A `SaveChangesAsync` inside the loop is the write-side form: Medium, because one batch per loop is usually the intent.

**Not a finding:**
- A loop over a handful of fixed items.
- A loop that deliberately processes one record per transaction (batch jobs), when the code says so.

**Fix:** fetch once (`Where(o => ids.Contains(o.Id))`, a join, or `Include`/`ThenInclude`), then loop over the in-memory result. Move `SaveChangesAsync` after the loop.

## EF-3 · Materialize first, filter after

**Severity:** Medium. High when the table is large.

- Find `*.cs`: `\.(ToList|ToArray)(Async)?\s*\(\s*\)\s*\)?\s*\.(Where|Select|OrderBy|OrderByDescending|Skip|Take|Count|Any|First|FirstOrDefault)\b`
- Find `*.cs`: `\.AsEnumerable\s*\(\s*\)\s*\.(Where|Select|OrderBy|OrderByDescending|Skip|Take)\b`

**Confirm:** the receiver must be an `IQueryable` from a `DbSet`. The finding is a query that pulls the whole table (or whole result of the earlier `Where`) into memory and filters there.

**Not a finding:** the receiver is already an in-memory collection (a method parameter typed `IEnumerable<T>` or `List<T>`, a cached list). `AsEnumerable()` used on purpose to run a function the provider cannot translate, after the database filter has already narrowed the rows.

**Fix:** move the predicate before `ToListAsync()`. If a function cannot be translated, filter in the database first and apply the rest in memory.

## EF-4 · Read-only queries tracked

**Severity:** Low

- Find `*.cs`: `\bToListAsync\s*\(`
- Find `*.cs`: `\bAsNoTracking(WithIdentityResolution)?\s*\(`
- Find `*.cs`: `UseQueryTrackingBehavior\s*\(`

**Confirm:** if `UseQueryTrackingBehavior(QueryTrackingBehavior.NoTracking)` is set on the context options, the rule does not apply. Otherwise, for each read path (a query returned to a controller, mapped to a DTO, or only iterated), check that `AsNoTracking()` is present. Tracking costs memory and time for entities nobody will save.

**Not a finding:** a query whose results are modified and saved in the same unit of work. A projection with `Select` into a non-entity type, which is not tracked anyway.

**Fix:** add `AsNoTracking()` to read-only queries, or set the default tracking behaviour to `NoTracking` on the context and use `AsTracking()` where you update.
