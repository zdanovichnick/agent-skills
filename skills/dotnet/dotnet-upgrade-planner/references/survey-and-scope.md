# Survey and scope

Read-only. No `dotnet` command, no network call, in this step.

## Finding the projects

- `Glob` for `**/*.sln`, `**/*.slnx` and `**/*.csproj` under the target folder, skipping `bin/` and `obj/`.
- A `.slnx` (the newer XML-free solution format) and a `.sln` can describe the same projects; if both exist, read the `.slnx` — newer tooling defaults to it — but confirm which one the repo's build actually uses (CI config, a README, or which one is newer) before assuming.

## Reading the current TFM

- Each `.csproj` can set `<TargetFramework>` (single) or `<TargetFrameworks>` (plural, semicolon-separated, for multi-targeting). A multi-targeted project needs every listed TFM carried through the rest of the workflow, not just the first one.
- A project can omit `<TargetFramework>` entirely and inherit it from `Directory.Build.props` in a parent folder. Read every `Directory.Build.props` between the project and the solution root; the one closest to the project wins.
- `global.json` can pin the SDK version used to build, which is separate from the TFM — note it, but do not treat an SDK pin as a reason the TFM cannot move. A newer TFM needs an SDK that shipped support for it; if `global.json` pins an SDK older than the target TFM needs, say so as a blocking prerequisite, not a footnote.

## Central package management

- If a `Directory.Packages.props` exists with `<ManagePackageVersionsCentrally>true</ManagePackageVersionsCentrally>`, package versions live there as `<PackageVersion>` entries, and each project's own `<PackageReference>` carries no `Version` attribute. The package-version diff (workflow step 5) targets `Directory.Packages.props` in this case, not the individual project files.
- Without central package management, each project's own `<PackageReference Version="...">` is the diff target, and the same package can legitimately be pinned to different versions in different projects — check each one, do not assume they match.

## What to record before moving on

For every project: its path, its current TFM(s), whether it inherits the TFM from `Directory.Build.props`, its `OutputType` (library vs. executable vs. test project — a test project needs its own row in the before/after test gate), and whether it uses central package management. This is the input to workflow steps 3 through 5.
