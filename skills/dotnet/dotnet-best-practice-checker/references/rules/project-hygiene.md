# Project hygiene

Reads `*.csproj`, `Directory.Build.props`, `Directory.Packages.props` and `global.json`. No code analysis.

## PRJ-1 · Target framework out of support or about to be

**Severity:** High for a version that is already out of support. Low (a heads-up) for a version whose end-of-support date is within about six months of today.

- Find `*.csproj`, `Directory.Build.props`: `<TargetFrameworks?>[^<]+</TargetFrameworks?>`

**Confirm:** read `references/support-policy.md` for the dates and for when they were checked. Compare against today's date, which you must read from the environment, not guess. Split `TargetFrameworks` on `;`.

**Not a finding:**
- `netstandard2.0` / `netstandard2.1` in a library that must serve older consumers (state that the choice is deliberate if a comment says so).
- `net4x` (.NET Framework): it has a separate support lifecycle that this skill does not track. List it under "Not checked".
- A multi-target project that lists a supported framework next to an old one, when the old one exists only for consumers that still need it.

**Fix:** move to a supported release (for an LTS line, the latest LTS). The upgrade is a code change plus a package update, not only a property edit: build, run the tests, and read the breaking-change notes for the versions you skip.

## PRJ-2 · Nullable reference types and warnings not enforced

**Severity:** Low. Medium for a new project that starts without them.

- Find `*.csproj`, `Directory.Build.props`: `<Nullable>[^<]*</Nullable>`
- Find `*.csproj`, `Directory.Build.props`: `<TreatWarningsAsErrors>[^<]*</TreatWarningsAsErrors>`
- Find `*.cs`: `#nullable\s+disable`

**Confirm:** a project is a candidate when neither its `.csproj` nor a `Directory.Build.props` above it sets `<Nullable>enable</Nullable>`, or when `#nullable disable` is widespread. Missing `TreatWarningsAsErrors` is reported only as an observation, and only when the project is otherwise warning-clean (a build shows zero warnings); making warnings fatal on a noisy project is churn, not progress.

**Not a finding:** a legacy project where the team has chosen to adopt nullable annotations gradually with `#nullable enable` per file.

**Fix:** `<Nullable>enable</Nullable>` in `Directory.Build.props` or the project; fix the warnings it raises in one pass; then consider `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>` for CI builds.

## PRJ-3 · Floating or inconsistent package versions

**Severity:** Low. Medium when the same package resolves to different major versions across projects in one solution.

- Find `*.csproj`, `Directory.Build.props`, `Directory.Packages.props`: `Version="[^"]*(\*|\[|\()[^"]*"`
- Find `*.csproj`, `Directory.Packages.props`: `<PackageReference\s+Include="[^"]+"\s+Version="[^"]+"` (list them all, then group by package name and compare versions)
- Find `Directory.Packages.props`: `ManagePackageVersionsCentrally`

**Confirm:** a floating version (`1.*`, `[1.0,)`) makes two builds of the same commit able to resolve different packages. Group the second Find's output by package: the same package at different versions in different projects is a finding. When there are three or more projects, no `Directory.Packages.props` and no `ManagePackageVersionsCentrally`, suggest central package management.

**Not a finding:** a deliberate range in a library's published dependency (a NuGet package that wants a minimum version) when it is in a project that is packed.

**Fix:** pin exact versions, and move versions to `Directory.Packages.props` with `<ManagePackageVersionsCentrally>true</ManagePackageVersionsCentrally>`.

## PRJ-4 · Known-vulnerable packages

**Severity:** High (the advisory severity is in the tool output; copy it, do not rate it yourself)

This rule needs the `dotnet` CLI and a network connection to the NuGet vulnerability source. Ask before running it: the command restores the projects first (it prints "Determining projects to restore...") and then queries the feed in the repo's NuGet config, so it can write `obj/` files and contact a private feed.

- Run (Bash or PowerShell), from the folder that holds the solution: `dotnet list <solution-or-project> package --vulnerable --include-transitive`
- Optional: `dotnet list <solution-or-project> package --deprecated`

**Confirm:** a finding comes only from the tool's output: package, resolved version, severity, advisory URL. Do not report a package as vulnerable from memory.

**Not a finding:** a project that has not been restored (the command says so). Tell the user to run `dotnet restore` first, or offer to run it.

**If the command cannot run** (no SDK, no network): record PRJ-4 under "Not checked" and say why.

**Fix:** move to the fixed version the advisory names. For a transitive package, add a direct reference at the fixed version (or use central package management with a transitive pin), then rebuild and run the tests.
