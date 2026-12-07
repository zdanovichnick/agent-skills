---
name: dotnet-license-exit
description: >-
  Review a .NET solution for NuGet packages that moved to commercial licensing when planning a renewal, version pin, or migration. Verify current terms with primary sources, identify exposed projects, and document the available choices. For AutoMapper, MediatR, and FluentAssertions migrations, use characterization tests and compare per-test results before and after an approved change. Use for licensing transitions rather than general upgrades.
license: MIT
metadata:
  version: "0.1.0"
---

# .NET License Exit Planner

Several widely used .NET packages changed from open-source to commercial licensing at a specific major version. Teams usually find out when a dependency bot opens the upgrade PR. This skill finds every exposed package, states the exposure with evidence, and — for the three packages with mature free replacements — performs the migration and proves it is behavior-preserving.

## Ground rules

- **Read first, write on approval.** Survey with Read, Grep and Glob only. Every write (a csproj change, a version pin, a rewritten file, a new characterization test) needs a yes from the user. A yes to one write does not cover the next.
- **Build and test on approval.** `dotnet restore`, `dotnet build`, `dotnet test` and `dotnet list package` each need a yes, separately from any write approval.
- **License terms are fetched live, every run.** `references/license-watchlist.md` says where to look and what changed as of its last review; it is a starting list, not a source. Every license claim in the report cites the URL fetched, the date, and a short quote. A claim that could not be re-verified live goes under "Could not verify," never into the findings.
- **Not legal advice.** The skill quotes license terms; it never decides whether the user's organization qualifies for a free tier (revenue thresholds, non-profit, non-production). That determination belongs to the user. Ask, record the answer, and proceed on it.
- **Exposure needs a resolved version.** A package is "exposed" only when a project resolves to a version at or above the commercial threshold, or when its version constraint allows an upgrade across it. Report which one, with the `file:line` of the reference.
- **The equivalence gate is not advisory.** A migration is done when the gate in `references/equivalence-gate.md` passes, not when the build is green. Never weaken an assertion, delete a test, or add a skip to get the gate to pass; a difference is a finding to report.
- **Keep the record honest.** Anything not run — a fetch that failed, a restore that was declined, a project with no tests — goes under "Not checked" with the reason. Never summarized as clean.

## Workflow

1. **Survey, read-only, no dotnet, no network.** Use `references/survey-and-inventory.md`. Inventory every `PackageReference`, `PackageVersion` (central package management), `packages.config` entry and, when `obj/project.assets.json` already exists, the resolved transitive versions. Also read `renovate.json`, `.github/dependabot.yml` and similar bot configs for rules that touch watched packages.
2. **Match against the watchlist, then verify live.** For each package on `references/license-watchlist.md` that the solution references, fetch the listed primary source and the package's NuGet license page for the resolved version. Record the threshold version, the license on each side of it, and any free-tier terms, each with URL, date and quote.
3. **Classify each hit.** Using the live terms: *Exposed now* (resolved version is commercial), *Upgrade trap* (resolved version is open-source but the constraint or a bot rule allows crossing the threshold), *Pinned safely* (an upper-bound range such as `[7,8)` already holds it below), or *Transitive only* (pulled in by another package — name the parent).
4. **Ask the license question once.** With AskUserQuestion, per exposed package: does the organization hold or intend to buy a license, qualify for a free tier (quote the live terms), or want to exit? Record the answer verbatim in the report. Use `references/exit-options.md` to lay out pin / license / migrate with their trade-offs.
5. **Baseline, on approval.** Build and run the full test suite on the current code with per-test results captured (`references/equivalence-gate.md`). This is the "before" side of the gate.
6. **Plan the exit, ask once.** For each package the user chose to exit, propose the concrete diff: a version pin, or a migration following the package's recipe — `references/recipe-fluentassertions.md`, `references/recipe-automapper.md`, `references/recipe-mediatr.md`. Migrations that need characterization tests first (AutoMapper, MediatR) propose those tests as the first write. Packages without a recipe get a pin-or-license recommendation only.
7. **Write on approval, one package at a time.** Characterization tests first, run them green against the old library, then swap. Never migrate two packages in one step — a failure must point at one change.
8. **Re-run the gate and compare.** Same build, same suite, same characterization tests. A test that passed before and fails after is a regression and is reported by name, not patched away.
9. **Report** with `references/report-template.md`: every license source fetched and quoted, every exposure with `file:line`, the user's license answers, every write, every build and test run with its result, and everything not run.

## Reference index

| File | Read it for |
|---|---|
| `references/survey-and-inventory.md` | Finding direct, central and transitive references; reading version ranges; dependency-bot configs |
| `references/license-watchlist.md` | Watched packages, the version where each changed, and the primary source to re-fetch |
| `references/exit-options.md` | Pin vs license vs migrate, the questions to ask, what each option costs |
| `references/equivalence-gate.md` | Per-test baseline, characterization tests, the before/after comparison rules |
| `references/recipe-fluentassertions.md` | FluentAssertions to AwesomeAssertions or Shouldly |
| `references/recipe-automapper.md` | AutoMapper to Mapperly or hand-written mapping, and the default-behavior differences that bite |
| `references/recipe-mediatr.md` | MediatR to Mediator (source-generated) or plain services, and the lifetime and pipeline differences |
| `references/report-template.md` | The report layout |
| `docs/VALIDATION.md` | Recorded fixture runs |

## Not included

Legal interpretation of any license, or a ruling on free-tier eligibility. Migration recipes for packages without a mature, free, API-close replacement (MassTransit, ImageSharp, QuestPDF are detected and reported, with pin-or-license options only). General NuGet updates, vulnerability-only bumps and target-framework upgrades. Non-.NET projects. One solution at a time.

## Safe use

Each write is confined to the solution the user named, and needs approval first. The live license checks fetch public pages (project sites, GitHub READMEs, nuget.org license pages); no repository content is sent, only the URLs are requested, and every fetch is cited in the report. `dotnet restore`, `build` and `test` pull packages from the feeds in the repo's NuGet configuration and write `bin/` and `obj/`; each asks first. No license keys or other secret values are read into the report or written to any file — when a license key is configured in code or config, the report names the location, never the value.
