# Breaking-change sources (live)

Fetch these at the start of every run that proposes a TFM bump. Do not reuse a list of breaking changes from a previous run or from training data — a .NET release adds a new set every November, and EF Core and ASP.NET Core each publish their own.

## Canonical starting points

- **Cross-version compatibility index** (runtime, libraries, SDK, and links to the category pages below): `https://learn.microsoft.com/en-us/dotnet/core/compatibility/`
- **ASP.NET Core breaking changes**, indexed across versions: `https://learn.microsoft.com/en-us/dotnet/core/compatibility/aspnetcore`
- **EF Core breaking changes**, indexed across versions: `https://learn.microsoft.com/en-us/dotnet/core/compatibility/entity-framework-core`
- Each per-version "What's new in .NET `<N>`" / "What's new in EF Core `<N>`" page also has its own "Breaking changes" section or linked page; the cross-version index above is usually the faster single fetch, but check a per-version page too when the index page does not give enough detail to write a grep pattern.

If any of these URLs 404s or redirects somewhere unexpected, `WebSearch` for the current equivalent (for example "ASP.NET Core breaking changes learn.microsoft.com") rather than guessing at a URL pattern.

## Which versions to fetch

Breaking changes are cumulative: a change introduced in EF Core 8 still applies to a project jumping straight from EF Core 6 to EF Core 10, even though it skips 7 and 9. Fetch (or read the relevant rows of) every version strictly after the current TFM up to and including the target — not just the target version's own page — or the run will miss changes introduced partway through the hop.

## Citing a fetch

For every breaking change carried into the triage step, record: the doc title and section, the exact URL fetched, the version it says the change was introduced in, and a short quote (a sentence or two, not the whole section) describing the change. A breaking change without a URL and a quote does not go into the proposal.

## EF Core and ASP.NET Core specifically

These two are named explicitly in this skill's scope because they are the frameworks most .NET web solutions actually depend on, and because their breaking-changes pages are structured differently from the general runtime one (EF Core's is organized by behavior area — query, migrations, change tracking; ASP.NET Core's by subsystem — hosting, Kestrel, MVC, minimal APIs, SignalR). Read the category relevant to what the repo's survey (workflow step 1) found it actually uses; a solution with no EF Core package reference has no EF Core breaking changes to fetch.
