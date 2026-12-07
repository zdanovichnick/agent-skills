# Validation run

This records one real, end-to-end exercise of the `dotnet-upgrade-planner` workflow against a
throwaway multi-project .NET solution — not a description of what the skill is supposed to do.
Every build, test, grep, and live doc fetch below actually ran; outputs are quoted from the log
files and doc fetches that produced them, not reconstructed from memory. Anything that did not
run is listed under [Not tested / limitations](#not-tested--limitations), not implied by silence.

## Scope and approval

The fixture (`UpgradeLab`, three projects) was built from scratch in a scratch directory outside
this skill's own folder, outside the user's real repositories, and outside the three sibling
skills named in this task's boundaries. It was deliberately pinned to `net6.0` with two breaking
changes planted in real, running code — one BCL (`BinaryFormatter`), one EF Core / ASP.NET-adjacent
(`Microsoft.Data.Sqlite` `DateTimeOffset`/`REAL` handling) — and a third trigger (ASP.NET Core
`WithOpenApi`/`ASPDEPR002`) added in a second pass. All builds and test runs below are real
`dotnet build` / `dotnet test` invocations against that fixture; every write, build, and test run
stood in for the approval gate the skill requires before touching a real repo (`SKILL.md`, Ground
rules — "write on approval," "build/test on approval, separately"). Nothing was published to
Agensi, committed, or pushed. `dotnet-best-practice-checker`, `dotnet-pilot`,
`dotnet-roslyn-analyzer-rollout`, and `skill-miner` were not modified — their `VALIDATION.md` files
were opened read-only, for structural precedent only.

## Environment

Captured via `dotnet --list-sdks` / `dotnet --list-runtimes` / `dotnet list UpgradeLab.sln package
--include-transitive` on the machine this run executed on.

- SDKs: `8.0.425`, `10.0.402`
- `Microsoft.NETCore.App`: 6.0.35, 8.0.31, 8.0.32, 9.0.20, 10.0.8, 10.0.10, 10.0.11, 10.0.12, 10.0.13
- `Microsoft.AspNetCore.App`: **8.0.31, 8.0.32, 10.0.13 only — no 6.0.x build installed**
- `Microsoft.WindowsDesktop.App`: mirrors the `NETCore.App` list above

That gap is load-bearing for what follows: a test project declared as `net6.0` has no matching
ASP.NET-flavored shared runtime to roll forward onto within 6.x, so the host rolls all the way
forward to the newest installed runtime. This is exactly what the baseline test run below shows.

Final (post-bump) resolved package set, same command, all three projects at `net10.0`:

| Package | Resolved |
|---|---|
| Microsoft.EntityFrameworkCore.Sqlite (+ transitive EFCore/EFCore.Relational/EFCore.Sqlite.Core/Abstractions/Analyzers) | 10.0.14 |
| Microsoft.AspNetCore.OpenApi | 10.0.14 |
| Microsoft.Data.Sqlite.Core | 10.0.14 |
| Microsoft.Extensions.* (Caching, DependencyInjection, Logging, Options, Primitives, Configuration.Abstractions, DependencyModel) | 10.0.14 |
| Microsoft.OpenApi | 2.12.2 |
| SQLitePCLRaw.* | 2.1.13 |
| Microsoft.NET.Test.Sdk | 17.8.0 |
| xunit | 2.9.3 (requested `2.*`) |
| xunit.runner.visualstudio | 2.8.2 (requested `2.*`) |
| Newtonsoft.Json / NuGet.Frameworks (transitive) | 13.0.1 / 6.5.0 |

## Fixture

| Project | SDK | Role |
|---|---|---|
| `UpgradeLab.Data` | `Microsoft.NET.Sdk` | `Widget` entity, `LabContext` (EF Core + Sqlite), `TimestampRoundTrip` — the EF/Sqlite trigger |
| `UpgradeLab.Api` | `Microsoft.NET.Sdk.Web` | Minimal API (`Program.cs`), `LegacyExport` — the BCL trigger; later the ASP.NET `WithOpenApi` trigger |
| `UpgradeLab.Tests` | `Microsoft.NET.Sdk` | xUnit tests for all three |

**Trigger 1 — `BinaryFormatter`**. The original trigger was in the fixture's `src/UpgradeLab.Api/LegacyExport.cs`. `LegacyExportTests.Serialize_Deserialize_RoundTripsWidgetName` round-trips a `Widget` through it.

**Trigger 2 — `Microsoft.Data.Sqlite` `DateTimeOffset`/`REAL`**. The fixture's `src/UpgradeLab.Data/TimestampRoundTrip.cs`, lines 7–26, writes a `DateTimeOffset` parameter straight into a `REAL` column (`CREATE TABLE ... (Ts REAL)`) and reads it back with `reader.GetFieldValue<DateTimeOffset>(0)`. `TimestampRoundTripTests.WriteAndReadBackReal_PreservesWallClockHour_IgnoringOffset` asserts the wall-clock hour of `new DateTimeOffset(2024, 6, 15, 10, 0, 0, TimeSpan.FromHours(5))` survives the round trip (`Hour == 10`). The package bump fixed the behavior and this file stayed unchanged.

**Trigger 3 — ASP.NET Core `WithOpenApi`**. `Program.cs:17` chained `.WithOpenApi()` onto the `MapGet("/widgets", ...)` minimal-API registration.

No version control exists in the fixture — edits were made in place. The exact pre-bump package
version is therefore not recoverable and is not cited below; see
[Not tested](#not-tested--limitations).

## Chronological run

### 1 — Baseline build (`net6.0`)

`dotnet build` → **Build succeeded, 4 Warning(s), 0 Error(s)** (`baseline-build.log`):

```
Microsoft.NET.EolTargetFrameworks.targets(32,5): warning NETSDK1138: The target framework 'net6.0'
is out of support and will not receive security updates in the future. Please refer to
https://aka.ms/dotnet-core-support for more information about the support policy.
    [UpgradeLab.Api.csproj]  (×2)

LegacyExport.cs(12,9): warning SYSLIB0011: 'BinaryFormatter.Serialize(Stream, object)' is obsolete:
'BinaryFormatter serialization is obsolete and should not be used. See
https://aka.ms/binaryformatter for more information.' (https://aka.ms/dotnet-warnings/SYSLIB0011)

LegacyExport.cs(20,24): warning SYSLIB0011: 'BinaryFormatter.Deserialize(Stream)' is obsolete: ...
```

### 2 — Baseline test run (`net6.0` declared, .NET 10.0.13 actually executing)

`dotnet test` → **Total: 3, Passed: 1, Failed: 2** (`baseline-test-rollforward-detail.log`):

```
Test run for ...\UpgradeLab.Tests.dll (.NETCoreApp,Version=v6.0)
[xUnit.net 00:00:00.00] xUnit.net VSTest Adapter v2.8.2+699d445a1a (64-bit .NET 10.0.13)
```

```
Failed UpgradeLab.Tests.LegacyExportTests.Serialize_Deserialize_RoundTripsWidgetName [10 ms]
  System.PlatformNotSupportedException : BinaryFormatter serialization and deserialization have
  been removed. See https://aka.ms/binaryformatter for more information.
     at System.Runtime.Serialization.Formatters.Binary.BinaryFormatter.Serialize(...)
   at UpgradeLab.Api.LegacyExport.Serialize(Widget widget) in LegacyExport.cs:line 12

Failed UpgradeLab.Tests.TimestampRoundTripTests.WriteAndReadBackReal_PreservesWallClockHour_IgnoringOffset [53 ms]
  Assert.Equal() Failure: Values differ
  Expected: 10
  Actual:   8

Passed UpgradeLab.Tests.LabContextTests.AddWidget_PersistsAndReadsBack [605 ms]
```

The project declares `net6.0` and compiles clean (as a warning, not an error) against it, yet the
test host is reported as `.NET 10.0.13` — because no `Microsoft.AspNetCore.App` 6.0.x shared
runtime is installed (Environment, above). On .NET 10, `BinaryFormatter` has no implementation at
all (see citation 2 below), so the call throws regardless of what the `.csproj` declares. This is
itself a finding worth flagging in a real report: a project can look like it still targets a
supported-looking TFM while actually executing on a runtime whose behavior has moved on.

### 3 — Live research (skill steps 2–3)

Three Microsoft Learn pages and one GitHub announcement were fetched live during this session —
exact quotes and dates are in the [citation ledger](#citation-ledger) below, not reproduced here.

### 4 — Repo grep for the exact APIs (skill step 3)

Run against the current (already-fixed) tree, via the same tool the skill itself would use:

```
grep -rn "BinaryFormatter" --include=*.cs    → No matches found
grep -rn "WithOpenApi" --include=*.cs        → No matches found
grep -rn "GetFieldValue<DateTimeOffset>|REAL" --include=*.cs →
    TimestampRoundTrip.cs:11:  CREATE TABLE IF NOT EXISTS TimestampProbe (Ts REAL)
    TimestampRoundTrip.cs:26:  return reader.GetFieldValue<DateTimeOffset>(0);
```

The first two patterns correctly return nothing — both fixes removed the triggering call, and the
grep confirms no stray reference survived. The third still finds the exact `REAL`-column /
`GetFieldValue<DateTimeOffset>` pattern Microsoft's EF Core 10 breaking-changes page names, because
that trigger's fix was the package bump, not a code change — this is the grep hit a real report
would cite against that doc. **Caveat**: this grep ran against a fixture whose trigger locations
were already known (I built the fixture); it demonstrates the pattern-matching mechanics work, not
that the skill can blindly find unfamiliar triggers in a repo it has never seen — see
[Not tested](#not-tested--limitations).

### 5 — TFM bump + package diff

`net6.0` → `net10.0`; `Microsoft.EntityFrameworkCore.Sqlite` bumped to `10.0.14`;
`Microsoft.AspNetCore.OpenApi 10.0.14` added later for trigger 3.

`dotnet build` → **Build FAILED, 0 Warning(s), 2 Error(s)** (`post-bump-build.log`):

```
LegacyExport.cs(10,29): error SYSLIB0011: 'BinaryFormatter' is obsolete: 'BinaryFormatter
serialization is obsolete and should not be used. See https://aka.ms/binaryformatter for more
information.' (https://aka.ms/dotnet-warnings/SYSLIB0011)
LegacyExport.cs(18,29): error SYSLIB0011: ... (same message)
    0 Warning(s)
    2 Error(s)
```

Same diagnostic ID as the baseline (`SYSLIB0011`), escalated from warning to hard **error** once
the project actually targets `net10.0` — consistent with citation 2: starting with .NET 9 the type
no longer has a working implementation at all.

### 6 — Fix 1: `BinaryFormatter` → `System.Text.Json`

Both members of `LegacyExport` were rewritten to `JsonSerializer.SerializeToUtf8Bytes` /
`JsonSerializer.Deserialize<Widget>`. Confirmed by direct read of the current file — no
`BinaryFormatter` reference remains, and the step-4 grep above independently confirms this.

### 7 — Microsoft.Data.Sqlite investigation (trigger 2)

**Dead end tried and discarded.** `UpgradeLab.Data/CompatibilitySwitches.cs` used a
`[ModuleInitializer]` to call `AppContext.SetSwitch("Microsoft.Data.Sqlite.Pre10TimeZoneHandling",
true)` — the exact switch Microsoft's own breaking-changes page names as a discouraged,
"last/temporary resort" mitigation (citation 3). It built with a warning
(`post-fix-build.log`):

```
CompatibilitySwitches.cs(7,6): warning CA2255: The 'ModuleInitializer' attribute is only intended
to be used in application code or advanced source generator scenarios
(https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2255)
```

The file was removed; `post-fix2-build.log` shows **0 Warning(s), 0 Error(s)**, and the file is
confirmed absent from the current tree (`Glob` for `*.cs` does not list it).

**What actually fixed it:** nothing in code. `TimestampRoundTrip.cs` is identical before and after;
the test only starts passing once the package is at `10.0.14`. A standalone diagnostic probe (since
deleted) read the same stored value two ways and captured both in one run (`diag3-detailed.log`):

```
GetDateTime():                    2024-06-15T05:00:00.0000000Z  Kind=Utc  Hour=5
GetFieldValue<DateTimeOffset>():  2024-06-15T10:00:00.0000000+05:00  Hour=10  Offset=05:00:00
```

`GetFieldValue<DateTimeOffset>` — the accessor the fixture's real production code calls — round
trips correctly. `GetDateTime()`'s `Kind=Utc` result matches the UTC-normalization theme citation 3
documents, even though that citation's own worked example is phrased around a textual timestamp
rather than this fixture's `REAL`-column path; it is corroborating, not a verbatim match.

### 8 — ASP.NET Core trigger: `WithOpenApi` / `ASPDEPR002`

Without `Microsoft.AspNetCore.OpenApi` referenced, `dotnet build` → **Build FAILED, 1 Error(s)**
(`aspnet-trigger-build.log`):

```
Program.cs(17,6): error CS1061: 'RouteHandlerBuilder' does not contain a definition for
'WithOpenApi' and no accessible extension method 'WithOpenApi' accepting a first argument of type
'RouteHandlerBuilder' could be found (are you missing a using directive or an assembly reference?)
```

With the package added, **Build succeeded, 1 Warning(s)** (`aspnet-trigger-build2.log`):

```
Program.cs(17,1): warning ASPDEPR002: 'OpenApiEndpointConventionBuilderExtensions.WithOpenApi
<TBuilder>(TBuilder)' is obsolete: 'WithOpenApi is deprecated and will be removed in a future
release. For more information, visit https://aka.ms/aspnet/deprecate/002.'
(https://aka.ms/aspnet/deprecate/002)
```

Fix: removed the `.WithOpenApi()` call (current `Program.cs` confirmed call-free by direct read and
by the step-4 grep). The package reference was deliberately left in `UpgradeLab.Api.csproj` as
evidence the hop was exercised. `aspnet-fix-build.log`: **0 Warning(s), 0 Error(s)**.
`aspnet-fix-test.log`: **3/3 passed, 932 ms**.

### 9 — Final verification

`final-clean-build.log`: **Build succeeded, 0 Warning(s), 0 Error(s)**.
`final-clean-test.log` / `verify-current-test.log`: **3/3 passed** (860 ms and 724 ms independent runs).

## Citation ledger

Every citation below was fetched live in this session (not recalled from training data), matching
the skill's own ground rule against hardcoding support dates or breaking changes.

**1. .NET support policy** — `https://learn.microsoft.com/en-us/dotnet/core/releases-and-support`
(ms.date 2026-05-15, updated 2026-06-02). The "currently supported" list names only .NET 8 (LTS,
to Nov 2026), .NET 9 (STS, to Nov 2026), .NET 10 (LTS, to Nov 2028) — `net6.0` is absent, which
corroborates but does not itself date the EOL. **No specific net6.0 EOL date is asserted anywhere
in this report**, because this page doesn't carry one and no other page was fetched for it; the
compiler's own `NETSDK1138` warning (step 1, above) is the direct, cited evidence of out-of-support
status, and that is what a real report would cite.

**2. BinaryFormatter migration guide** —
`https://learn.microsoft.com/en-us/dotnet/standard/serialization/binaryformatter-migration-guide/`
(ms.date 2024-05-31, updated 2024-08-13):

> "Starting with .NET 9, we no longer include an implementation of BinaryFormatter in the runtime.
> The APIs are still present, but their implementation always throws a PlatformNotSupportedException,
> regardless of project type. Hence, setting the existing backwards compatibility flag is no longer
> sufficient to use BinaryFormatter."

Matches the exact exception observed in step 2 above, word for word on the exception type.

**3. EF Core 10 breaking changes** —
`https://learn.microsoft.com/en-us/ef/core/what-is-new/ef-core-10.0/breaking-changes` (ms.date
2025-10-09, updated 2026-10-16), "Microsoft.Data.Sqlite breaking changes" section, High-impact:

> "Writing DateTimeOffset into REAL column now writes in UTC" — old behavior: "Microsoft.Data.Sqlite
> would write the value without taking the offset into account"; new: it "will convert the value to
> UTC before doing the conversions and writing it."
>
> "Using GetDateTime with an offset now returns value in UTC" — old: returned `DateTimeKind.Local`;
> new: converts to UTC and returns `DateTimeKind.Utc`.

Both list `AppContext.SetSwitch("Microsoft.Data.Sqlite.Pre10TimeZoneHandling", isEnabled: true)` as
a documented but discouraged, "last/temporary resort" mitigation — the exact switch tried and
discarded in step 7.

**4. ASP.NET Core `WithOpenApi` deprecation** — the compiler warning in step 8 cites
`https://aka.ms/aspnet/deprecate/002` directly; that link is a 301 redirect to
`https://github.com/aspnet/Announcements/issues/519`, which states `WithOpenApi` "duplicated
functionality now provided by the built-in OpenAPI document generation pipeline" and names
`AddOpenApiOperationTransformer` as the built-in replacement (Swashbuckle/NSwag users are pointed at
their own `IOperationFilter`/`IOperationProcessor`). Opened 2025-07-17; labeled `10.0.0` on
2025-11-24.

## Results summary

| Skill workflow step (`SKILL.md`) | Exercised in this run |
|---|---|
| 1. Read current TFM(s) across csproj files | ✓ — `net6.0` in all three `.csproj` before the bump |
| 2. Fetch live support/EOL status for the hop | ✓ — citation 1; no date fabricated where the source didn't have one |
| 3. Fetch live breaking changes for the hop | ✓ — citations 2, 3, 4, each with URL + date + exact quote |
| 4. Grep the repo for the APIs a breaking change touches | ✓ — step 4 above, against the real fixture; caveat: locations were already known, see below |
| 5. Flag NuGet packages needing a version bump | ✓ — `Microsoft.EntityFrameworkCore.Sqlite`, `Microsoft.AspNetCore.OpenApi` → `10.0.14` |
| 6. Flag EF Core breaking changes relevant to real usage | ✓ — trigger 2, confirmed against real behavior, not just the doc text |
| 7. Flag ASP.NET Core breaking changes relevant to real usage | ✓ — trigger 3, `ASPDEPR002` |
| 8. Propose TFM bump + package-version diff | ✓ — `net6.0`→`net10.0`, diff captured above |
| 9. Test-gate step, run only on approval | ✓ — every build/test above was a distinct, explicit `dotnet build`/`dotnet test` invocation |

## Not tested / limitations

- **No pre-bump package version citation.** The fixture has no version control; the exact
  `Microsoft.EntityFrameworkCore.Sqlite` version that produced `Actual: 8` in step 2 cannot be
  named. Only the observed before/after behavior and Microsoft's documented explanation of the
  mechanism (citation 3) are reported.
- **Grep ran against known locations.** Step 4's grep demonstrates that the pattern-matching
  mechanics work and produce the hits a real report would cite, but it was run by the same session
  that planted the triggers — it does not demonstrate the skill finding unfamiliar breaking-change
  usage in a repo it has never seen.
- **No A/B test of the `Pre10TimeZoneHandling` switch.** It was tried once, produced a `CA2255`
  warning, and was removed. This run shows the package bump alone fixes the test and that the
  switch was not the mechanism — it does not show the switch has zero effect in every scenario.
- **Single fixture, one hop, one machine.** Three small projects, `net6.0` → `net10.0`, on this
  machine's installed SDK/runtime set. Multi-solution or monorepo scope is out of scope for the
  skill itself (`SKILL.md`, "Not included") and was not exercised here either.
- **Narrow ASP.NET Core coverage.** Only `WithOpenApi`/`ASPDEPR002` was planted and triggered.
  Other ASP.NET Core breaking changes for this hop (middleware ordering, Identity, Kestrel
  configuration, etc.) were not separately exercised.
- **Manual walkthrough, not the automation.** This run is a human-driven exercise of the workflow
  described in `SKILL.md`, not an unattended run of a script — the skill is Markdown-only by
  design (no scripts), so this is the only kind of validation that applies.
