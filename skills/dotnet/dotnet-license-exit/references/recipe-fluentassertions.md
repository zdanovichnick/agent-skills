# Recipe: FluentAssertions

Two targets. Pick with the user.

| Target | Effort | Fit |
|---|---|---|
| **AwesomeAssertions** (community fork, Apache 2.0 per its NuGet page) | Low: package swap plus namespace change in 9.x | Large suites that want the same API |
| **Shouldly** | High: every assertion rewritten | Teams that want to leave the API family entirely |

Fetch the AwesomeAssertions upgrade guide (`docs/_pages/upgradingtov9.md`) and release notes (`docs/_pages/releases.md`) live before starting; the lists below come from them and can move. The upgrade guide covers only the namespace change ("no functional changes"). The member renames are in the **8.0.0** section of the release notes, so a 7.x → 9.x move takes both.

## To AwesomeAssertions

1. **Choose the major version.** 8.0.0 renamed members and dropped .NET Core 2.x/3.x, but kept the `FluentAssertions` namespace. 9.0.0 renamed every namespace from `FluentAssertions` to `AwesomeAssertions`, renamed the assembly and targets .NET 8. Check the supported frameworks on the NuGet page for the version chosen against the test projects' target frameworks.
2. **Stage the namespace change.** The upstream guide's approach: add global usings for the old namespaces to each test csproj, remove the explicit `using FluentAssertions...;` lines, then swap the package and change the global usings in one place.
   ```xml
   <ItemGroup>
     <Using Include="FluentAssertions" />
     <Using Include="FluentAssertions.Execution" />
     <Using Include="FluentAssertions.Extensions" />
   </ItemGroup>
   ```
3. **Swap the package** (`FluentAssertions` → `AwesomeAssertions`) in each csproj or in `Directory.Packages.props`, and change the global usings to `AwesomeAssertions`, `AwesomeAssertions.Execution`, `AwesomeAssertions.Extensions`.
4. **Fix renamed members** reported by the build. Examples from the 8.0.0 release notes: `HaveCountGreaterOrEqualTo` → `HaveCountGreaterThanOrEqualTo`; `EquivalencyAssertionOptions` → `EquivalencyOptions`; `ExcludingNestedObjects` → `WithoutRecursing`. Code that extended the library (custom `IEquivalencyStep`, uses of `FluentAssertions.Common`) needs the extensibility section of the release notes.
5. **Gate.** Same test names, same outcomes, no new skips (`equivalence-gate.md`).

If a MediatR → Mediator migration follows, its `Task` → `ValueTask` change breaks async assertions: AwesomeAssertions 9.6.0 has no `ThrowAsync` on a `Func<ValueTask<T>>` (CS1061, observed). Wrap the call as `async () => await sender.Send(...)`; the subject and expected exception stay the same.

## To Shouldly

Rewrite file by file. Translate meaning, not method names — check each against the Shouldly docs fetched live, and flag any assertion with no exact equivalent instead of approximating it. The cases that most often lose strictness:

- `BeEquivalentTo` (structural, member-by-member, configurable ordering) has no one-call equivalent. Decide per call: compare the specific members, or keep a small helper. Never replace it with reference equality.
- Collection order: say explicitly whether the original assertion was order-sensitive.
- `because` messages: keep them as Shouldly's custom-message argument where they carry meaning.

## Pinning instead

`[7,8)` on every `FluentAssertions` reference (or once in `Directory.Packages.props`), plus a bot ignore rule for major updates. The FluentAssertions README states version 7 stays open source and receives important fixes; quote the live README in the report.
