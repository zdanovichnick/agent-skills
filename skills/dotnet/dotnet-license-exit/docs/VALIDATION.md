# Validation

**Status: one fixture run recorded (2026-10-28). All three migrations passed the equivalence gate, after the gate caught three behavior changes. The fixture's own tests missed both AutoMapper changes and flagged only a symptom of the MediatR one.**

## Scope and approval

- Who ran it: the skill's author, following `SKILL.md` step by step in one session. This was not a cold-start invocation by an independent agent and not an install from Agensi.
- Approvals: the operator asked for the fixture to be built and the skill run against it, which covered every write, restore, build and test below. The per-write `AskUserQuestion` prompts were not exercised interactively.
- License decisions (workflow step 4): **operator-supplied, for test purposes only.** The fixture belongs to no organization. The decision recorded for all three packages was "exit by migration; preserve existing behavior exactly." No free-tier eligibility was assessed.

## Environment

- Windows 11 Pro 10.0.26200, .NET SDK `10.0.403` (8.0.425 also installed, not used).
- All projects target `net10.0`.
- Package sources: nuget.org only.

## Fixture

`D:\ProjectsMy\LicenseExitLab` (`LicenseExitLab.slnx`), built for this run. Exposures planted:

| Package | Where | Planted trap |
|---|---|---|
| `AutoMapper` 15.1.3 | `src/LicenseExitLab.App/LicenseExitLab.App.csproj:10` | `Order.Lines` is a nullable `List<OrderLine>?`. `Total` uses `MapFrom(s => s.Lines!.Sum(...))`. `CustomerName` flattens a nullable `Customer` |
| `MediatR` 13.1.0 | `src/LicenseExitLab.App/LicenseExitLab.App.csproj:11` | Two open pipeline behaviors (`LoggingBehavior`, `ValidationBehavior`). Handlers inject a scoped `OrderStore`, which stands in for a `DbContext`, and a scoped `ExecutionLog`. One notification has two handlers, and the first throws on request |
| `FluentAssertions` 7.2.0 | `tests/LicenseExitLab.Tests/LicenseExitLab.Tests.csproj:11` | Plain minimum version. The tests use `HaveCountGreaterOrEqualTo` and `ThrowAsync` on a `Send` lambda |
| Dependabot | `.github/dependabot.yml:3` | NuGet ecosystem with no `ignore` rule |

The fixture's own suite has 5 tests (`OrderTests.cs`). One sanity build and test (5/5 passed) ran before the workflow started, so `obj/project.assets.json` already existed at survey time.

## Run, in order

### 1. Survey (read-only)

- Grep of `PackageReference|PackageVersion|VersionOverride` over `*.csproj/props/targets` found the three watched packages at the lines above. There was no `Directory.Packages.props` or `packages.config`.
- `project.assets.json` resolved `AutoMapper/15.1.3`, `MediatR/13.1.0` (which pulls in `MediatR.Contracts/2.0.1`) and `FluentAssertions/7.2.0`.
- AutoMapper and MediatR also resolve **in the test project, through its `ProjectReference`** to the App project. The survey reference did not cover this case (fixed below).
- `LicenseKey` grep: no matches.
- `.github/dependabot.yml:3`: NuGet updates with no ignore rule, so major updates are allowed.

### 2. Live license checks (all fetched 2026-10-28)

| Package | URL | Quote / finding |
|---|---|---|
| FluentAssertions | https://github.com/fluentassertions/fluentassertions (README) | "Versions 8 and beyond are free for open-source projects and non-commercial use, but commercial use requires a paid license." / "Version 7 will remain fully open-source indefinitely and receive bugfixes and other important corrections." |
| FluentAssertions 7.2.0 | https://www.nuget.org/packages/FluentAssertions/7.2.0 | Declares `Apache-2.0` |
| FluentAssertions 8.0.0 | https://www.nuget.org/packages/FluentAssertions/8.0.0 | No license expression, only a "License Info" link |
| AutoMapper, MediatR | https://www.jimmybogard.com/automapper-and-mediatr-commercial-editions-launch-today/ (dated Jul 2, 2025) | "AutoMapper v15.0" and "MediatR v13.0" are "released under the new dual license agreement": RPL 1.5 and the Lucky Penny Software Commercial License. Community edition: "Companies and individuals under $5,000,000 in gross annual revenue", plus non-profits under the same budget, educational use and non-production environments. Runtime: "I don't restrict usage of these products with a missing/invalid/expired license key" |
| AutoMapper 15.1.3 | https://www.nuget.org/packages/AutoMapper/15.1.3/License | "Your license to Lucky Penny Software source code and/or binaries is governed by the Reciprocal Public License 1.5" |
| MediatR 13.1.0 | https://www.nuget.org/packages/MediatR/13.1.0/License | Same Lucky Penny text: RPL 1.5, or the commercial license |
| AutoMapper 14.0.0 | https://www.nuget.org/packages/AutoMapper/14.0.0 | `MIT` |
| MediatR 12.5.0 | https://www.nuget.org/packages/MediatR/12.5.0 | `Apache-2.0` |

Last open-source versions, confirmed against the NuGet flat-container version lists rather than from memory:

- AutoMapper **14.0.0** (the next is 15.0.0).
- MediatR **12.5.0** (the next is 13.0.0).
- FluentAssertions **7.2.2** (the next is 8.0.0).

Replacement licenses, checked live:

- `Riok.Mapperly` 4.3.1: `Apache-2.0`.
- `Mediator.Abstractions` 3.0.2: MIT, from the `/License` text "MIT License".
- AwesomeAssertions: Apache 2.0 per the recipe. Its NuGet license page was **not re-fetched in this run** (see "Not tested").

### 3. Exposure, as classified

| Package | Resolved | Constraint | Status | Parent |
|---|---|---|---|---|
| AutoMapper | 15.1.3 | `LicenseExitLab.App.csproj:10` | Exposed now | — (also flows to `LicenseExitLab.Tests` via `ProjectReference`) |
| MediatR | 13.1.0 | `LicenseExitLab.App.csproj:11` | Exposed now | — (same) |
| FluentAssertions | 7.2.0 | `LicenseExitLab.Tests.csproj:11` | Upgrade trap | — (`dependabot.yml:3` has no ignore rule) |

### 4. Baseline

`dotnet build LicenseExitLab.slnx --no-incremental -nologo -v q`: 0 warnings, 0 errors.
`dotnet test LicenseExitLab.slnx --no-build -nologo -v q --logger "trx;LogFileName=before.trx" --results-directory .gate`: exit 0; **5 passed, 0 failed, 0 skipped**.

### 5. Characterization tests (first write)

These were added in `tests/LicenseExitLab.Tests/Characterization/` and written with xUnit `Assert`, not the assertion library being migrated:

- `GetOrder_SampleOrder_MatchesGolden` (×2: populated and all-null), against golden JSON.
- `GetOrder_ExistingOrder_RunsBehaviorsAroundHandlerInRegistrationOrder`.
- `PlaceOrder_NewOrder_RunsNotificationHandlersInsidePipelineInOrder`.
- `PlaceOrder_AuditHandlerThrows_PropagatesOriginalExceptionAndSkipsLaterHandlers`.
- `GetOrder_OrderPlacedInAnotherScope_ReturnsNull`.
- `ExecutionLog_RequestInAnotherScope_IsNotShared`.

Golden files were never typed by hand. On the first run the helper wrote `*.received.json` and failed (2 failed, 10 passed). The received files were reviewed, then promoted. AutoMapper 15.1.3 produced this for the all-null order:

```json
{ "Id": 8, "CustomerName": null, "Lines": [], "Total": 0, "Note": null }
```

That output pins three AutoMapper behaviors:

- A null collection maps to an empty list.
- A null-forgiving `MapFrom` expression evaluates to `0` instead of throwing.
- Flattening a null `Customer` gives `null`.

Re-run on the old libraries (`characterization-old.trx`): **12 passed, 0 failed, 0 skipped**. The golden files' SHA-256 hashes were recorded at this point. They were re-checked after each migration and matched every time.

### 6. FluentAssertions → AwesomeAssertions 9.6.0

The upgrade guide was fetched live (`docs/_pages/upgradingtov9.md`). It lists **no API renames** and says 9.0 has "no functional changes". The live `releases.md` shows that the member renames (`HaveCountGreaterOrEqualTo` → `HaveCountGreaterThanOrEqualTo`, `EquivalencyAssertionOptions` → `EquivalencyOptions`, `ExcludingNestedObjects` → `WithoutRecursing`) shipped in **8.0.0**. 9.0.0 changed the namespace and assembly and targets .NET 8. The recipe attributed the renames to 9.0 (fixed below).

Steps, following the recipe:

1. Stage global usings and remove `using FluentAssertions;`. Build: 0 errors.
2. Swap the package and the usings. Build: **1 error**, `OrderTests.cs(20,29): error CS1061: ... does not contain a definition for 'HaveCountGreaterOrEqualTo'`.
3. Rename the member. Build: 0 errors.

Gate (`after-fa.trx`): **12/12 passed; 0 differences by test name**; goldens unchanged.

### 7. AutoMapper → Mapperly 4.3.1

The Mapperly mapper and flattening docs were fetched live. The flattening page does not say what happens when an intermediate object is null.

First, the literal port: `[MapPropertyFromSource(nameof(OrderDto.Total), Use = nameof(ComputeTotal))]` with `ComputeTotal` => `order.Lines!.Sum(...)`, AutoMapper removed, and RMG012/RMG020 raised to errors in `.editorconfig`. **Build: 0 warnings, 0 errors.**

| Run | Result | What the gate saw |
|---|---|---|
| `after-am-naive.trx` | 11 passed, **1 failed** | `order-all-null`: `System.ArgumentNullException : Value cannot be null. (Parameter 'source')` at `OrderMapper.ComputeTotal`, `OrderMapper.cs:line 11`. All 5 of the fixture's own tests passed |
| `after-am-fix1.trx`, with `ComputeTotal` made null-safe (`?.Sum(...) ?? 0m`) | 11 passed, **1 failed** | `order-all-null`: `Expected: ... "Lines": [] ... Actual: ... "Lines": null`. This difference had been hidden behind the first one |
| `after-am.trx`, with an explicit `MapLines` that returns `[]` for null, applied through `[MapProperty(..., Use = nameof(MapLines))]` | **12/12 passed; 0 differences** | Goldens unchanged |

`CustomerName: null` matched on the first try, so Mapperly 4.3.1's flattening of a null intermediate gives `null` here. That is observed, not documented.

Each golden difference stopped the migration for a decision. Both decisions were operator-supplied: keep the old behavior, change the mapper, never the golden file.

At the end, AutoMapper was absent from all source and from both `project.assets.json` files.

### 8. MediatR → Mediator 3.0.2

The README was fetched live. "Differences from MediatR" lists the singleton default lifetime, `ValueTask`, and no generic messages. It does **not** say what `ForeachAwaitPublisher` does when a handler throws.

Placement: `Mediator.SourceGenerator` and `Mediator.Abstractions` both went in `LicenseExitLab.App`. The fixture has no executable host and App is the only project with handlers. This deviates from the README's "edge/outermost" guidance.

First, the literal port with default options: signatures changed to `ValueTask`, behaviors call `next(message, cancellationToken)`, and `options.PipelineBehaviors` keeps the old order. The test files changed `using MediatR;` to `using Mediator;`.

- Build: **1 error**, `OrderTests.cs(46,28): error CS1061: 'FunctionAssertions<ValueTask<OrderDto>>' does not contain a definition for 'ThrowAsync'`. AwesomeAssertions 9.6.0 has no `ThrowAsync` for a `Func<ValueTask<T>>`. The test was changed from `() => sender.Send(...)` to `async () => await sender.Send(...)`; the characterization test already used that form.
- Then the build gave 0 errors.

| Run | Result | What the gate saw |
|---|---|---|
| `after-mediatr-naive.trx`, with the singleton default | 7 passed, **5 failed** | `GetOrder_OrderPlacedInAnotherScope_ReturnsNull`: `Assert.Null() Failure ... Actual: OrderDto { CustomerName = "Ada", Id = 7, ... }`, so **an order from one scope was visible from another**. Pipeline and notification order tests failed with `Actual: []`, because behaviors wrote to the root provider's log. The fixture's own `PlaceOrder_NewOrder_NotifiesAuditAndEmail` also failed |
| `after-mediatr-validated.trx`, adding `ValidateScopes`/`ValidateOnBuild` to `TestHost` (recipe step 4) | **12 failed** at container build | `Cannot consume scoped service 'LicenseExitLab.App.Orders.OrderStore' from singleton 'LicenseExitLab.App.Orders.GetOrderHandler'`. All 10 captive registrations were named |
| `after-mediatr.trx`, with `options.ServiceLifetime = ServiceLifetime.Transient` to match MediatR's transient handlers | **12/12 passed; 0 differences** | Goldens unchanged |

Observed in the final run: when the first notification handler throws, Mediator 3.0.2's default `ForeachAwaitPublisher` propagates the original `InvalidOperationException` ("Audit store unavailable") and does not run the second handler. MediatR 13.1.0 behaved the same way.

**Characterization-test weakness found:** `ExecutionLog_RequestInAnotherScope_IsNotShared` **passed** under the captive singleton. Its `Assert.DoesNotContain` holds vacuously when the scope's log is empty. Other tests caught the leak, but this one could not have. It was left as written, because changing a test mid-gate would muddy the comparison. The gate reference now requires scope tests to assert what *is* present (fixed below).

At the end, MediatR was absent from all source and from both `project.assets.json` files.

## Results summary

| Workflow step | Result |
|---|---|
| 1 Survey | Found all 3 watched packages with `file:line`, the bot rule and the transitive project-reference flow |
| 2 Live license check | 8 primary pages fetched and quoted; last open-source versions confirmed from NuGet version lists |
| 3 Classify | 2 exposed now, 1 upgrade trap |
| 4 License question | Operator-supplied, not exercised interactively |
| 5 Baseline | 5/5 passed, TRX saved |
| 7 Characterization | 7 tests added; green on the old libraries (12/12) |
| FluentAssertions gate | Passed: 12/12, 0 differences |
| AutoMapper gate | Passed after catching 2 behavior changes that a green build and the fixture's own 5 tests missed |
| MediatR gate | Passed after catching the captive scoped dependency (cross-scope data leak) |
| Final vs original baseline | The 5 original tests all still pass; the only differences are the 7 added tests (absent → passed) |
| Goldens edited | Never (SHA-256 matched after every step) |

## Skill changes made because of this run

- `references/recipe-fluentassertions.md`: renames attributed to AwesomeAssertions 8.0.0 and the namespace change to 9.0.0. Added the `ThrowAsync` / `ValueTask` break.
- `references/recipe-automapper.md`: added rows for `MapFrom` expression null-safety and for flattening a null intermediate object.
- `references/recipe-mediatr.md`: added the `ValueTask` break in assertion code, the observed `ValidateOnBuild` behavior, how to set the lifetime option, and the observed throw behavior of the default publisher. Generator placement when there is no host.
- `references/equivalence-gate.md`: characterization tests must not use the assertion library being migrated. The received-file procedure and hashing for goldens. Scope and isolation tests must assert presence, not only absence. Re-run after each fix, because one failing golden shows only its first difference.
- `references/survey-and-inventory.md`: exposure that flows through a `ProjectReference`.
- `references/license-watchlist.md`: added a column for the last open-source version, confirmed on 2026-10-28.

## Not tested

- Interactive approvals and the `AskUserQuestion` license prompt (the decisions were operator-supplied).
- Shouldly, hand-written mapping and plain-services targets.
- `ProjectTo` / EF Core projections, `ReverseMap`, `BeforeMap`/`AfterMap`, existing-target mapping, runtime-typed `Map`.
- MediatR stream requests, pre/post processors, exception handlers, generic requests.
- Central package management, `packages.config`, Renovate configs, a configured `LicenseKey`.
- Detection of MassTransit, ImageSharp or QuestPDF.
- A solution where `project.assets.json` is missing.
- The AwesomeAssertions NuGet license page and the AwesomeAssertions 9.6.0 framework list (not re-fetched; the build on `net10.0` succeeded).
- A real `DbContext`; the fixture uses a scoped in-memory store.
- Only `net10.0` / SDK 10.0.403.
- The fixture's TRX files are in `D:\ProjectsMy\LicenseExitLab\.gate`. Its step snapshots were kept in a temporary scratch directory and are not durable.
