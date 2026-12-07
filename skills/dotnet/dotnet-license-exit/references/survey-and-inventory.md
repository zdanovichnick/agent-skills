# Survey and inventory

Read-only. No `dotnet` commands, no network, in this step.

## Where references live

| Source | What to read |
|---|---|
| `*.csproj`, `*.fsproj`, `*.vbproj` | `<PackageReference Include="..." Version="..." />`, including `VersionOverride` |
| `Directory.Packages.props` | `<PackageVersion Include="..." Version="..." />` when `ManagePackageVersionsCentrally` is true; also `<GlobalPackageReference>` |
| `Directory.Build.props` / `.targets` | Package references inherited by every project below that folder |
| `packages.config` | Legacy projects: `<package id="..." version="..." />` |
| `obj/project.assets.json` | Resolved versions, including transitive ones. Read it only if it already exists; never restore to create it during the survey |

Skip `bin/`, `obj/` (except `project.assets.json`), `node_modules/` and `.git/`.

## Reading a version constraint

| Written | Meaning | Classify as |
|---|---|---|
| `7.2.0` | Minimum 7.2.0, no upper bound | Upgrade trap if the commercial threshold is above it |
| `[7,8)` | At least 7, below 8 | Pinned safely, if 8 is the threshold |
| `[7.2.0]` | Exactly 7.2.0 | Pinned safely |
| `7.*` | Floating within 7.x | Pinned safely for a major-version threshold |
| `*` | Floating, any version | Upgrade trap |

A plain version is a minimum, not a pin — restore picks the lowest applicable version, but any tool that bumps it (a bot, a "update all packages" click) can cross the threshold. Report that as an upgrade trap.

## Transitive references

In `project.assets.json`, `targets.<tfm>.<Package>/<version>.dependencies` lists what each package pulls in. When a watched package appears only transitively, name the parent package that brings it in; the exit is then a decision about the parent.

A watched package also flows through a `ProjectReference`: a test project referencing an app project resolves the app's packages in its own `project.assets.json`. Report it once, at the project that declares it, and list the referencing projects. Do not count it as a separate exposure.

When `project.assets.json` is missing, transitive exposure goes under "Not checked — no restore output" unless the user approves `dotnet list <solution> package --include-transitive`.

## Dependency-bot configs

Check `renovate.json`, `renovate.json5`, `.github/renovate.json`, `.github/dependabot.yml` and `.azuredevops/dependabot.yml` for each watched package. A rule that allows major updates for it (or the absence of an ignore rule) means the next bot PR crosses the threshold — record the `file:line`.

## License keys already configured

Grep for license configuration of watched packages (for AutoMapper and MediatR, `LicenseKey` set in the `AddAutoMapper` / `AddMediatR` configuration). Report the location only. Never print the value.
