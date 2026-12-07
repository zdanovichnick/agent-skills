---
name: dotnet-upgrade-planner
description: Plans and validates a .NET target-framework (TFM) upgrade for an existing solution. Reads the current TargetFramework(s) across every csproj, fetches Microsoft's current support/EOL policy and the official breaking-changes and migration docs for the specific hop at run time (never from a hardcoded list), greps the repo for the APIs and patterns those breaking changes actually touch, flags EF Core and ASP.NET Core breaking changes and the NuGet package versions that need to move with the new TFM, and proposes the TFM bump plus a package-version diff. Runs tests before and after the bump. Requires approval for writes, builds, and test runs. Use when asked to plan, scope or validate moving a .NET project or solution to a newer target framework, or to check what a TFM bump would break. Do not use for general NuGet dependency updates that are not tied to a target-framework change, a best-practice or analyzer audit of code that is not about to move TFM, or non-.NET projects.
when_to_use: A .sln, .slnx or .csproj is present and the user wants to move to a newer TargetFramework (for example net6.0 to net10.0), wants to know what a TFM bump would break, or wants the current .NET support/EOL status checked before committing to a target.
license: MIT
metadata:
  version: "0.1.0"
---

# .NET Upgrade Planner

Plans a .NET target-framework bump for an existing solution: what the new TFM requires, what breaks, what needs a version bump, and whether the test suite still passes. The breaking-changes list is never hardcoded — every run fetches Microsoft's current docs for the specific hop and cites what it read, because the list changes with every .NET release.

## Ground rules

- **Read first, write on approval.** Survey with Read, Grep and Glob only. Every write (a TFM change, a package-version bump, a source fix for a breaking change) needs a yes from the user. A yes to one write does not cover the next.
- **Build and test on approval.** `dotnet build` and `dotnet test` each need a yes, separately from any write approval and from each other.
- **Never hardcode support dates or breaking changes.** Fetch Microsoft's current pages for this specific run and cite what was read: the URL, the date fetched, and a short quote. A claim from training data or memory is not a citation and does not go in the report.
- **A breaking change is only in scope if the repo uses it.** Confirm every candidate with a grep hit and a read of the surrounding code before it goes in the proposal. A breaking change with no matching usage goes under "Checked, not applicable," not in the findings.
- **Package-version bumps are confirmed, not assumed.** The convention that an EF Core or ASP.NET-related package's major version tracks the target .NET major version holds often, not always; check the package's own current version listing before proposing a number.
- **The test gate is not advisory.** Run the existing suite before the bump (baseline) and after (regression check), both only on approval. Never edit a test, or the code under test, just to make the suite pass after the bump — a new failure is a finding to report, not a bug to silently fix.
- **Keep the record honest.** Anything not run — a fetch that failed, a build that failed, a suite that does not exist — goes under "Not checked" with the reason. Never summarized as passing or clean.

## Workflow

1. **Survey, read-only, no dotnet, no network.** Find `*.sln`, `*.slnx` and `*.csproj` under the target folder, skipping `bin/` and `obj/`. Read every project's `TargetFramework`/`TargetFrameworks`, `Directory.Build.props`, `Directory.Packages.props` (central package management) and `global.json`. Use `references/survey-and-scope.md`. Record the current TFM(s) — a solution can have more than one.
2. **Baseline test run, on approval.** Before any write, ask to build and run the existing test suite on the current TFM and save the result. This is the "before" side of the gate. A solution with no test project goes under "Not checked."
3. **Check support/EOL status live.** Use `references/support-policy-check.md` to fetch Microsoft's current support-policy page. State today's date against the live table, and flag it if the requested target (or the nearest LTS) is at or near end of support — recommend the next LTS instead when it is, rather than proceeding toward a target that is about to stop receiving patches.
4. **Fetch the breaking-changes docs for the hop, live, and confirm real usage.** Use `references/breaking-change-sources.md` for the canonical doc URLs (runtime/BCL, EF Core, ASP.NET Core) and fetch the pages that cover every version between the current TFM and the target, not just the two endpoints — a change introduced partway through is still a change you hit. For each candidate, cite the URL, the section and a short quote, then use `references/usage-triage.md` to turn it into a grep pattern and confirm a real hit before keeping it. Drop the rest into "Checked, not applicable."
5. **Check package versions.** Use `references/package-version-diff.md`. Read every `PackageReference` and `Directory.Packages.props` entry and flag the ones that need a version bump for the new TFM — EF Core and ASP.NET-related packages first, then anything else pinned below the new TFM's floor.
6. **Propose the diff, ask once.** Show the exact `csproj`/`Directory.Packages.props` changes and the confirmed breaking-change code fixes as one diff. Ask with AskUserQuestion: apply this diff, apply part of it, or stop.
7. **Write on approval, then build.** Apply the approved TFM and package changes and the approved breaking-change fixes, one bucket at a time. Build with the command in `references/build-and-test-gate.md`. A build that fails goes to "Not checked" with the first error line; do not keep editing code to force a pass without saying so in the report.
8. **Rebuild and re-test, compare.** Run the same test suite again on the new TFM and compare to the baseline from step 2. A test that passed before and fails after is a regression and is reported as one, not patched away.
9. **Report** with `references/report-template.md`. List every write, every build and test run with its result, every doc fetched and cited, and everything not run.

## Reference index

| File | Read it for |
|---|---|
| `references/survey-and-scope.md` | Finding TFMs across csproj files, multi-targeting, central package management, `Directory.Build.props` inheritance |
| `references/support-policy-check.md` | The live EOL/support check: canonical URL, how to read it, what "near EOL" means, the staleness rule |
| `references/breaking-change-sources.md` | Canonical breaking-changes doc URLs per category (runtime, EF Core, ASP.NET Core) and how to cite what was fetched |
| `references/usage-triage.md` | Turning a breaking-change doc entry into a grep pattern; the confirm-or-drop rule |
| `references/package-version-diff.md` | NuGet package version-bump conventions for a TFM change, and how to verify rather than assume |
| `references/build-and-test-gate.md` | The build/test commands, the before/after gate, the honesty rules |
| `references/report-template.md` | The report layout |
| `docs/VALIDATION.md` | The recorded fixture run: what was fetched, what was found, the real build and test output |

## Not included

General NuGet dependency updates that are not tied to a target-framework change — version bumps for their own sake, or vulnerability-only bumps unrelated to the TFM, are a different job (a dependency-upgrade tool, not this one). Code review or architecture advice unrelated to the upgrade. IDE and code-style rules. Non-.NET projects. Multi-solution or monorepo orchestration — one solution at a time. A breaking change this skill cannot find on a currently-published Microsoft doc page is reported as "could not verify this one live," never filled in from memory.

## Safe use

Each write is confined to the solution the user named, and needs approval first. The live research steps (3 and 4) call out to Microsoft's public documentation hosts to read breaking-changes and support pages — no repository content is sent in these requests, only the doc URLs are fetched, and every fetch is cited in the report. `dotnet build` and `dotnet test` restore packages from the NuGet feeds in the repo's configuration and write `bin/` and `obj/`; both ask first. No secret values are written to any file or report.
