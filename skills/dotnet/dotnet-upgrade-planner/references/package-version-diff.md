# Package-version diff

## Where versions live

- Central package management: `Directory.Packages.props`, one `<PackageVersion Include="..." Version="..." />` per package. The diff targets this file.
- Otherwise: each project's own `<PackageReference Include="..." Version="..." />`. The same package can be pinned to different versions in different projects; check each `.csproj`, not just one.

## Which packages need a bump

1. **EF Core packages** (`Microsoft.EntityFrameworkCore`, `Microsoft.EntityFrameworkCore.Design`, provider packages like `Microsoft.EntityFrameworkCore.SqlServer` or `Microsoft.EntityFrameworkCore.Sqlite`, and `Microsoft.EntityFrameworkCore.Tools`). The common convention is that the package's major version tracks the target .NET major version (EF Core 10.x targets net10.0, mirroring how EF Core 8.x targeted net8.0) — but confirm the actual current version for the target TFM against the package's NuGet listing or release notes rather than assuming the convention holds, since a provider package (especially a third-party one such as a PostgreSQL provider) does not always ship on the same cadence as `Microsoft.EntityFrameworkCore` itself.
2. **Any package whose own documentation states a minimum TFM** above the project's current one, or a maximum TFM below the target one. `dotnet list package --outdated` run against the project (on approval, like any `dotnet` command) surfaces some of these; it is a cross-check, not a substitute for reading a package's own release notes when the repo depends on specific behavior from it.
3. **Packages that are framework-provided, not NuGet-provided, for ASP.NET Core** (the `Microsoft.AspNetCore.App` shared framework) generally need no explicit version bump — they come from the SDK/TFM itself. Only flag an ASP.NET Core-named package if the project references it explicitly as a `PackageReference` (a legacy pattern, or a package that was split out of the shared framework at some point) rather than relying on the shared framework.

## Recording the diff

For each package: current version, proposed version, and the one-line reason (tracks target TFM; current version does not support target TFM; current version is end-of-life per its own release notes). A version bump proposed with no reason is not a finding, it is a guess.
