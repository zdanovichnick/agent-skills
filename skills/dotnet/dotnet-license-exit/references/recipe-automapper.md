# Recipe: AutoMapper

Targets: **Mapperly** (`Riok.Mapperly`, source generator, Apache 2.0 — confirm on its NuGet page) or **hand-written mapping**. Mapperly suits regular, name-matched shapes; hand-written suits types where most members need custom logic. Decide per profile, not once for the solution.

Fetch the Mapperly configuration docs live (`https://mapperly.riok.app/docs/configuration/mapper/`) before starting.

## Default behaviors that change results

These are the differences characterization tests exist for. Each changes output silently — the build stays green.

| Behavior | AutoMapper default | Mapperly default | Action |
|---|---|---|---|
| Null source collection | Destination gets an **empty** collection (AutoMapper docs, "Handling null collections"; changed only by `AllowNullCollections = true`) | Null is assigned to a nullable target (`AllowNullPropertyAssignment` is true by default) | Read `AllowNullCollections` and per-member `AllowNull`/`DoNotAllowNull` in the profiles. Where the old result was an empty collection, reproduce it explicitly. The null-input golden files catch this |
| `MapFrom` expression over a null member (e.g. `s.Lines!.Sum(...)`) | The expression is null-guarded: the member gets its default (`0`) instead of throwing (observed, AutoMapper 15.1.3) | A user method with the same body runs as written and throws (`ArgumentNullException` from `Enumerable.Sum`, observed) | Port each `MapFrom` body as null-safe code (`?.`/`??`) that returns what AutoMapper returned. A `!` in the old expression is a sign of this |
| Flattening through a null intermediate (`CustomerName` from a null `Customer`) | Destination gets `null` | Destination got `null` in the one case run (Mapperly 4.3.1, not stated in its flattening docs) | Keep it in the all-null golden file |
| Null source object, non-nullable return | Configuration-dependent | `ThrowOnMappingNullMismatch` is true by default: throws `ArgumentNullException` | Match the old behavior per method |
| Unmapped members | Silent unless `AssertConfigurationIsValid()` is called; checks destination members only | Build diagnostics: `RMG012` (unmapped target), `RMG020` (unmapped source) | Raise both to errors in `.editorconfig`, then ignore members deliberately with `[MapperIgnoreTarget]` / `[MapperIgnoreSource]` / `[MapperIgnore]` |
| `BeforeMap` / `AfterMap` | Configuration hooks | No hooks; wrap the generated method in a user method marked `[UserMapping(Default = true)]` | Port each hook into the wrapper |
| `ForMember(... MapFrom(...))`, value resolvers, type converters | Supported | `[MapProperty]` for renames; custom logic as user-implemented methods | If most members of a type need this, write that mapping by hand |
| `ProjectTo<T>()` (EF Core) | Supports explicit expansion, runtime parameters, `MaxDepth` | `IQueryable<T>` projection methods; some features are not supported in projections (the null-handling options are ignored there) | Characterize each `ProjectTo` call with the SQL it generates (`ToQueryString()`) before and after, against the same DbContext |
| Runtime-typed `Map(object, Type, Type)` | Supported | Not available — source generation needs types at compile time | Replace with explicit dispatch, or keep hand-written |
| Existing-target mapping (`Map(src, dest)`) | Clears destination collections first | Existing-target methods (`void Map(S s, D d)`) | Check collection-merge semantics in the golden tests |

## Steps

1. **Inventory** every `Profile`, `CreateMap<,>`, `ReverseMap()`, `ProjectTo<>`, resolver and converter, with `file:line`.
2. **Characterize first** (`equivalence-gate.md`): golden JSON per type pair, populated and all-null inputs; `ToQueryString()` for each projection. Run green against AutoMapper.
3. **Migrate one profile at a time.** One `[Mapper]` partial class per profile; `ReverseMap()` becomes a second method. Inject the mapper where `IMapper` was injected (Mapperly mappers can be static, or registered as singletons).
4. **Run characterization and the full suite after each profile.** A golden-file difference stops the migration until the user decides.
5. **Remove** the AutoMapper package and its `AddAutoMapper` registration only when no profile remains, and remove any configured license key location from configuration (report where it was, not the value).
