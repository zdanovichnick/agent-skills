# License watchlist

**This table is a starting list, not a source.** It was last reviewed on 2026-10-28. Licensing terms, thresholds and support windows change; every run re-fetches the primary source for each package the solution references and cites what it read. A row that disagrees with the live source is reported as "watchlist out of date" and the live source wins.

| Package ID(s) | Commercial from | Last open-source version (NuGet, 2026-10-28) | Open-source side | Primary source to fetch | Recipe |
|---|---|---|---|---|---|
| `FluentAssertions` | 8.0.0 | 7.2.2 (Apache-2.0) | 7.x — README: "Version 7 will remain fully open-source indefinitely" | `https://github.com/fluentassertions/fluentassertions` README | `recipe-fluentassertions.md` |
| `AutoMapper` | 15.0 | 14.0.0 (MIT) | Earlier releases stay under the license in force at their release | `https://www.jimmybogard.com/automapper-and-mediatr-commercial-editions-launch-today/` | `recipe-automapper.md` |
| `MediatR` | 13.0 | 12.5.0 (Apache-2.0) | Same as AutoMapper | Same as AutoMapper | `recipe-mediatr.md` |
| `MassTransit*` | 9.x | Not checked | v8 stays open source; the end of v8 support differs between sources | `https://masstransit.io/support` and the v9 announcement it links to | None — pin or license |
| `SixLabors.ImageSharp*` | 3.0 (Six Labors Split License) | Not checked | The packaged license text varies by version; read the one for the resolved version | `https://www.nuget.org/packages/SixLabors.ImageSharp/<version>/License` | None — pin or license |
| `QuestPDF` | Not confirmed — read the version from the live license page | Not checked | Free tier has a revenue threshold and excludes some organization types | `https://www.questpdf.com/license/` | None — pin or license |

## What to extract from each fetch

- The first version under the new terms, and the last version under the old ones (confirm the last open-source version against the package's NuGet version list, not from memory).
- The license name on each side.
- Free-tier terms, quoted exactly: thresholds, exclusions, registration requirements.
- Whether the commercial version enforces a license at runtime or by honor system. (The AutoMapper/MediatR launch post says a missing key logs a message and does not block usage.)

## Free-tier terms are the user's call

Quote them, then ask. Never infer an organization's revenue, funding or status from the repository or anywhere else.

## Adding a package

A package belongs here when a primary source (the maintainer's own site, README or NuGet license text) states a license change at a specific version. A blog post alone is not enough.
