# Validation record

This file records the rollout run on a synthetic .NET solution. Run date: 2026-10-18. Every build below ran on the machine listed under Environment. Logs are copied from build output. The scratch folder appears as `<scratch>\` and the user profile as `<home>\`.

## Scope and approval

- Builds ran only on the synthetic fixture described below, in a scratch folder outside this package. No other project was built.
- The fixture is not shipped. This package is Markdown only.

## What ran and what did not

Ran:

- `dotnet build --no-incremental` on the fixture before triage (build 1) and after triage (build 2).
- Probe builds of the same fixture under each analysis setting (see the probe table).
- One failed baseline build without the EF Core provider package. It is excluded from every count.

Not run:

- No real project. Only the synthetic fixture was built.
- No multi-target project, no target older than `net10.0`, and no `EnableNETAnalyzers` case.
- No Linux or macOS run, and no other SDK version.
- The EF Core fixes compiled. Their SQL was not executed against a database.
- The full-path dedupe the skill requires was not run. Only the file-name dedupe below was run.
- `AnalysisMode=None` with the `.editorconfig` block was not run.
- Bulk `.editorconfig` entries under `Default` or `Recommended` were not run.
- The full list of `AnalysisLevel` values was not checked.

## Environment

- Windows 11 Pro 10.0.26200.
- .NET SDKs installed: 8.0.425 and 10.0.402. `dotnet --version` reports 10.0.402, and that SDK built the fixture.
- The fixture has no `global.json`.

## Fixture

A synthetic solution, `RollHub`, with two projects. Both target `net10.0` with `Nullable` and `ImplicitUsings` enabled.

| Project | Package reference | Source files |
|---|---|---|
| `src/RollHub.Core` | `Microsoft.Extensions.Logging.Abstractions` 10.0.0 | `OrderService.cs` |
| `src/RollHub.Api` | `Microsoft.EntityFrameworkCore.Sqlite` 10.0.0 | `Program.cs`, `ShopContext.cs` |

Setup commands, in order:

```bash
dotnet new sln -n RollHub --format sln --force
dotnet sln RollHub.sln add src/RollHub.Core/RollHub.Core.csproj src/RollHub.Api/RollHub.Api.csproj
```

Problems hit during setup:

- `dotnet new sln` without `--format sln` created both `RollHub.sln` and `RollHub.slnx` on SDK 10. The fix was `--format sln`, and the `.slnx` was removed.
- `dotnet sln add` failed when run before the project files existed. The project files were written first.
- Without the EF Core provider package, `FromSqlRaw` is not found on `DbSet` (CS1061). The package is in the fixture. The failed baseline is excluded from the counts.

Setup files:

`Directory.Build.props` sets the analysis mode:

```xml
<Project>
  <PropertyGroup>
    <AnalysisMode>Recommended</AnalysisMode>
  </PropertyGroup>
</Project>
```

`.editorconfig` holds the block below. The `[*.cs]` section matches the block in `references/editorconfig-severities.md`.

```ini
[*.cs]
dotnet_diagnostic.ASP0000.severity = warning
dotnet_diagnostic.CA1031.severity = warning
dotnet_diagnostic.CA1068.severity = warning
dotnet_diagnostic.CA1727.severity = warning
dotnet_diagnostic.CA1827.severity = warning
dotnet_diagnostic.CA1829.severity = warning
dotnet_diagnostic.CA1848.severity = warning
dotnet_diagnostic.CA1849.severity = warning
dotnet_diagnostic.CA1851.severity = warning
dotnet_diagnostic.CA1860.severity = warning
dotnet_diagnostic.CA1862.severity = warning
dotnet_diagnostic.CA1869.severity = warning
dotnet_diagnostic.CA2000.severity = warning
dotnet_diagnostic.CA2016.severity = warning
dotnet_diagnostic.CA2100.severity = warning
dotnet_diagnostic.CA2200.severity = warning
dotnet_diagnostic.CA2201.severity = warning
dotnet_diagnostic.CA2208.severity = warning
dotnet_diagnostic.CA2254.severity = warning
dotnet_diagnostic.CA5359.severity = warning
dotnet_diagnostic.CA5399.severity = warning
dotnet_diagnostic.CS4014.severity = warning
dotnet_diagnostic.EF1002.severity = warning
dotnet_diagnostic.EF1003.severity = warning
```

## Pristine sources

The fixture source before any analyzer setup or triage edit:

<details>
<summary>Pristine sources (six files)</summary>


**`RollHub.sln`**

```text
﻿
Microsoft Visual Studio Solution File, Format Version 12.00
# Visual Studio Version 17
VisualStudioVersion = 17.0.31903.59
MinimumVisualStudioVersion = 10.0.40219.1
Project("{2150E333-8FDC-42A3-9474-1A3956D46DE8}") = "src", "src", "{827E0CD3-B72D-47B6-A68D-7590B98EB39B}"
EndProject
Project("{FAE04EC0-301F-11D3-BF4B-00C04F79EFBC}") = "RollHub.Core", "src\RollHub.Core\RollHub.Core.csproj", "{9060831D-0871-4E7A-A760-D1805499F368}"
EndProject
Project("{FAE04EC0-301F-11D3-BF4B-00C04F79EFBC}") = "RollHub.Api", "src\RollHub.Api\RollHub.Api.csproj", "{2878470F-89E5-4039-BE02-93A26BD2C07D}"
EndProject
Global
	GlobalSection(SolutionConfigurationPlatforms) = preSolution
		Debug|Any CPU = Debug|Any CPU
		Debug|x64 = Debug|x64
		Debug|x86 = Debug|x86
		Release|Any CPU = Release|Any CPU
		Release|x64 = Release|x64
		Release|x86 = Release|x86
	EndGlobalSection
	GlobalSection(ProjectConfigurationPlatforms) = postSolution
		{9060831D-0871-4E7A-A760-D1805499F368}.Debug|Any CPU.ActiveCfg = Debug|Any CPU
		{9060831D-0871-4E7A-A760-D1805499F368}.Debug|Any CPU.Build.0 = Debug|Any CPU
		{9060831D-0871-4E7A-A760-D1805499F368}.Debug|x64.ActiveCfg = Debug|Any CPU
		{9060831D-0871-4E7A-A760-D1805499F368}.Debug|x64.Build.0 = Debug|Any CPU
		{9060831D-0871-4E7A-A760-D1805499F368}.Debug|x86.ActiveCfg = Debug|Any CPU
		{9060831D-0871-4E7A-A760-D1805499F368}.Debug|x86.Build.0 = Debug|Any CPU
		{9060831D-0871-4E7A-A760-D1805499F368}.Release|Any CPU.ActiveCfg = Release|Any CPU
		{9060831D-0871-4E7A-A760-D1805499F368}.Release|Any CPU.Build.0 = Release|Any CPU
		{9060831D-0871-4E7A-A760-D1805499F368}.Release|x64.ActiveCfg = Release|Any CPU
		{9060831D-0871-4E7A-A760-D1805499F368}.Release|x64.Build.0 = Release|Any CPU
		{9060831D-0871-4E7A-A760-D1805499F368}.Release|x86.ActiveCfg = Release|Any CPU
		{9060831D-0871-4E7A-A760-D1805499F368}.Release|x86.Build.0 = Release|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Debug|Any CPU.ActiveCfg = Debug|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Debug|Any CPU.Build.0 = Debug|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Debug|x64.ActiveCfg = Debug|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Debug|x64.Build.0 = Debug|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Debug|x86.ActiveCfg = Debug|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Debug|x86.Build.0 = Debug|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Release|Any CPU.ActiveCfg = Release|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Release|Any CPU.Build.0 = Release|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Release|x64.ActiveCfg = Release|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Release|x64.Build.0 = Release|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Release|x86.ActiveCfg = Release|Any CPU
		{2878470F-89E5-4039-BE02-93A26BD2C07D}.Release|x86.Build.0 = Release|Any CPU
	EndGlobalSection
	GlobalSection(SolutionProperties) = preSolution
		HideSolutionNode = FALSE
	EndGlobalSection
	GlobalSection(NestedProjects) = preSolution
		{9060831D-0871-4E7A-A760-D1805499F368} = {827E0CD3-B72D-47B6-A68D-7590B98EB39B}
		{2878470F-89E5-4039-BE02-93A26BD2C07D} = {827E0CD3-B72D-47B6-A68D-7590B98EB39B}
	EndGlobalSection
EndGlobal
```

**`src/RollHub.Api/Program.cs`**

```csharp
using System.Net;
using RollHub.Core;

var builder = WebApplication.CreateBuilder(args);
builder.Services.AddSingleton<OrderService>();
builder.Services.BuildServiceProvider();

ServicePointManager.ServerCertificateValidationCallback = (sender, cert, chain, errors) => true;
using var client = new HttpClient(new HttpClientHandler { CheckCertificateRevocationList = false });

var app = builder.Build();
app.MapGet("/", () => "ok");
app.Run();
```

**`src/RollHub.Api/RollHub.Api.csproj`**

```xml
<Project Sdk="Microsoft.NET.Sdk.Web">

  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.EntityFrameworkCore.Sqlite" Version="10.0.0" />
    <ProjectReference Include="../RollHub.Core/RollHub.Core.csproj" />
  </ItemGroup>

</Project>
```

**`src/RollHub.Api/ShopContext.cs`**

```csharp
using Microsoft.EntityFrameworkCore;

public sealed class Order
{
    public int Id { get; set; }
}

public sealed class ShopContext(DbContextOptions<ShopContext> options) : DbContext(options)
{
    public DbSet<Order> Orders => Set<Order>();
}

public static class OrderQueries
{
    public static IQueryable<Order> ByIdConcat(ShopContext db, string id) =>
        db.Orders.FromSqlRaw("select * from Orders where Id = " + id);

    public static IQueryable<Order> ByIdInterpolated(ShopContext db, string id) =>
        db.Orders.FromSqlRaw($"select * from Orders where Id = {id}");
}
```

**`src/RollHub.Core/OrderService.cs`**

```csharp
using System.Text.Json;
using Microsoft.Extensions.Logging;

namespace RollHub.Core;

public sealed class OrderService(ILogger<OrderService> logger)
{
    public async Task<string> ReadOrderAsync(string path, CancellationToken ct)
    {
        var text = File.ReadAllText(path);
        await Task.Delay(10, ct);
        return text;
    }

    public async Task<int> CountPendingAsync(CancellationToken ct, List<int> ids)
    {
        await Task.Delay(1, ct);
        return ids.Count() > 0 ? ids.Count : 0;
    }

    public async Task StartBackgroundAsync(CancellationToken ct)
    {
        Task.Delay(100, ct);
        await Task.Yield();
    }

    public async Task<string> FetchAsync(string path, CancellationToken ct)
    {
        await Task.Delay(10);
        return await File.ReadAllTextAsync(path, ct);
    }

    public int Twice(IEnumerable<int> items) => items.Count() + items.Sum();

    public string SafeParse(string raw)
    {
        try
        {
            return JsonSerializer.Deserialize<string>(raw) ?? string.Empty;
        }
        catch (Exception ex)
        {
            logger.LogWarning(ex, "Parse failed");
            return string.Empty;
        }
    }

    public string Serialize(object value) =>
        JsonSerializer.Serialize(value, new JsonSerializerOptions { WriteIndented = true });

    public void Log(int orderId)
    {
        logger.LogInformation($"Order {orderId} processed");
        logger.LogInformation("order {order_id} processed", orderId);
    }

    public bool HasKey(string raw) => raw.ToLower() == "key";

    public void Validate(string value)
    {
        if (value.Length == 0) throw new Exception("empty order");
        if (value is null) throw new ArgumentNullException("Order value must not be null");
    }

    public void Rethrow(string value)
    {
        try
        {
            Validate(value);
        }
        catch (InvalidOperationException ex)
        {
            throw ex;
        }
    }

    public int Measure()
    {
        var stream = new MemoryStream();
        stream.WriteByte(1);
        return (int)stream.Length;
    }

    public bool AnyPending(List<int> ids) => ids.Any();
}
```

**`src/RollHub.Core/RollHub.Core.csproj`**

```xml
<Project Sdk="Microsoft.NET.Sdk">

  <PropertyGroup>
    <TargetFramework>net10.0</TargetFramework>
    <ImplicitUsings>enable</ImplicitUsings>
    <Nullable>enable</Nullable>
  </PropertyGroup>

  <ItemGroup>
    <PackageReference Include="Microsoft.Extensions.Logging.Abstractions" Version="10.0.0" />
  </ItemGroup>

</Project>
```

</details>

## Changes from pristine to the analyzed state

`diff -ruN` from the pristine sources to the fixture folder after triage. The diff includes the setup files and the triage edits. Build 1 ran before the triage edits, and build 2 ran after them, in the same folder.

<details>
<summary>Diff (89 changed lines)</summary>

```diff
diff -ruN '--exclude=bin' '--exclude=obj' fixture-src/.editorconfig run1/.editorconfig
--- fixture-src/.editorconfig	1970-01-01 02:00:00.000000000 +0200
+++ run1/.editorconfig	2026-10-18 12:28:08.697757100 +0300
@@ -0,0 +1,25 @@
+[*.cs]
+dotnet_diagnostic.ASP0000.severity = warning
+dotnet_diagnostic.CA1031.severity = warning
+dotnet_diagnostic.CA1068.severity = warning
+dotnet_diagnostic.CA1727.severity = warning
+dotnet_diagnostic.CA1827.severity = warning
+dotnet_diagnostic.CA1829.severity = warning
+dotnet_diagnostic.CA1848.severity = warning
+dotnet_diagnostic.CA1849.severity = warning
+dotnet_diagnostic.CA1851.severity = warning
+dotnet_diagnostic.CA1860.severity = warning
+dotnet_diagnostic.CA1862.severity = warning
+dotnet_diagnostic.CA1869.severity = warning
+dotnet_diagnostic.CA2000.severity = warning
+dotnet_diagnostic.CA2016.severity = warning
+dotnet_diagnostic.CA2100.severity = warning
+dotnet_diagnostic.CA2200.severity = warning
+dotnet_diagnostic.CA2201.severity = warning
+dotnet_diagnostic.CA2208.severity = warning
+dotnet_diagnostic.CA2254.severity = warning
+dotnet_diagnostic.CA5359.severity = warning
+dotnet_diagnostic.CA5399.severity = warning
+dotnet_diagnostic.CS4014.severity = warning
+dotnet_diagnostic.EF1002.severity = warning
+dotnet_diagnostic.EF1003.severity = warning
diff -ruN '--exclude=bin' '--exclude=obj' fixture-src/Directory.Build.props run1/Directory.Build.props
--- fixture-src/Directory.Build.props	1970-01-01 02:00:00.000000000 +0200
+++ run1/Directory.Build.props	2026-10-18 12:28:08.618772300 +0300
@@ -0,0 +1,5 @@
+<Project>
+  <PropertyGroup>
+    <AnalysisMode>Recommended</AnalysisMode>
+  </PropertyGroup>
+</Project>
diff -ruN '--exclude=bin' '--exclude=obj' fixture-src/src/RollHub.Api/ShopContext.cs run1/src/RollHub.Api/ShopContext.cs
--- fixture-src/src/RollHub.Api/ShopContext.cs	2026-10-18 12:21:06.262860500 +0300
+++ run1/src/RollHub.Api/ShopContext.cs	2026-10-18 12:32:20.094454600 +0300
@@ -13,8 +13,8 @@
 public static class OrderQueries
 {
     public static IQueryable<Order> ByIdConcat(ShopContext db, string id) =>
-        db.Orders.FromSqlRaw("select * from Orders where Id = " + id);
+        db.Orders.FromSql($"select * from Orders where Id = {id}");
 
     public static IQueryable<Order> ByIdInterpolated(ShopContext db, string id) =>
-        db.Orders.FromSqlRaw($"select * from Orders where Id = {id}");
+        db.Orders.FromSql($"select * from Orders where Id = {id}");
 }
diff -ruN '--exclude=bin' '--exclude=obj' fixture-src/src/RollHub.Core/OrderService.cs run1/src/RollHub.Core/OrderService.cs
--- fixture-src/src/RollHub.Core/OrderService.cs	2026-10-18 12:21:06.172083100 +0300
+++ run1/src/RollHub.Core/OrderService.cs	2026-10-18 12:33:32.211597900 +0300
@@ -1,3 +1,4 @@
+using System.Diagnostics.CodeAnalysis;
 using System.Text.Json;
 using Microsoft.Extensions.Logging;
 
@@ -7,7 +8,7 @@
 {
     public async Task<string> ReadOrderAsync(string path, CancellationToken ct)
     {
-        var text = File.ReadAllText(path);
+        var text = await File.ReadAllTextAsync(path, ct);
         await Task.Delay(10, ct);
         return text;
     }
@@ -32,6 +33,7 @@
 
     public int Twice(IEnumerable<int> items) => items.Count() + items.Sum();
 
+    [SuppressMessage("Design", "CA1031", Justification = "Parser boundary: malformed input must yield an empty string, not an exception.")]
     public string SafeParse(string raw)
     {
         try
@@ -68,9 +70,9 @@
         {
             Validate(value);
         }
-        catch (InvalidOperationException ex)
+        catch (InvalidOperationException)
         {
-            throw ex;
+            throw;
         }
     }
 
```

</details>

## Build 1: setup only, before triage

Command, run from the solution folder:

```bash
dotnet build RollHub.sln --no-incremental -nologo -v q
```

Result: `Build succeeded.`, 46 Warning(s), 0 Error(s), Time Elapsed 00:00:02.40.

- 44 unique analyzer positions: 25 for the cited IDs and 19 for other IDs.
- The other 2 summary warnings are NU1903 restore advisories on `SQLitePCLRaw.lib.e_sqlite3` 2.1.11. Each appears twice in the log (inline and in the summary). They are reported as data and not triaged.

<details>
<summary>Full log, build 1 (sanitized)</summary>

```text
<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj : warning NU1903: Package 'SQLitePCLRaw.lib.e_sqlite3' 2.1.11 has a known high severity vulnerability, https://github.com/advisories/GHSA-2m69-gcr7-jv3q [<scratch>\run1\RollHub.sln]
<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj : warning NU1903: Package 'SQLitePCLRaw.lib.e_sqlite3' 2.1.11 has a known high severity vulnerability, https://github.com/advisories/GHSA-2m69-gcr7-jv3q
<scratch>\run1\src\RollHub.Core\OrderService.cs(23,9): warning CS4014: Because this call is not awaited, execution of the current method continues before the call is completed. Consider applying the 'await' operator to the result of the call. [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(15,28): warning CA1068: Method 'RollHub.Core.OrderService.CountPendingAsync(System.Threading.CancellationToken, System.Collections.Generic.List<int>)' should take CancellationToken as the last parameter (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1068) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(18,16): warning CA1829: Use the "Count" property instead of Enumerable.Count() (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1829) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(10,20): warning CA1849: 'File.ReadAllText(string)' synchronously blocks. Await 'File.ReadAllTextAsync(string, CancellationToken)' instead. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1849) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(29,15): warning CA2016: Forward the 'ct' parameter to the 'Delay' method or pass in 'CancellationToken.None' explicitly to indicate intentionally not propagating the token (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2016) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(15,28): warning CA1822: Member 'CountPendingAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(27,31): warning CA1822: Member 'FetchAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(21,23): warning CA1822: Member 'StartBackgroundAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(8,31): warning CA1822: Member 'ReadOrderAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(57,43): warning CA1311: Specify a culture or use an invariant version to avoid implicit dependency on current culture (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1311) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(49,41): warning CA1869: Avoid creating a new 'JsonSerializerOptions' instance for every serialization operation. Cache and reuse instances instead. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1869) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(53,31): warning CA1873: Evaluation of this argument may be expensive and unnecessary if logging is disabled (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1873) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(54,9): warning CA1873: Evaluation of this argument may be expensive and unnecessary if logging is disabled (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1873) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(48,19): warning CA1822: Member 'Serialize' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(53,9): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(53,31): warning CA2254: The logging message template should not vary between calls to 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2254) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(54,9): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(43,13): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogWarning(ILogger, Exception?, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(54,31): warning CA1727: Use PascalCase for named placeholders in the logging message template (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1727) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(57,39): warning CA1862: Prefer using 'string.Equals(string, StringComparison)' to perform a case-insensitive comparison, but keep in mind that this might cause subtle changes in behavior, so make sure to conduct thorough testing after applying the suggestion, or if culturally sensitive comparison is not required, consider using 'StringComparison.OrdinalIgnoreCase' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1862) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(57,39): warning CA1304: The behavior of 'string.ToLower()' could vary based on the current user's locale settings. Replace this call in 'OrderService.HasKey(string)' with a call to 'string.ToLower(CultureInfo)'. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1304) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(61,38): warning CA2201: Exception type System.Exception is not sufficiently specific (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2201) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(62,34): warning CA2208: Method Validate passes 'Order value must not be null' as the paramName argument to a ArgumentNullException constructor. Replace this argument with one of the method's parameter names. Note that the provided parameter name should have the exact casing as declared on the method. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2208) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(62,9): warning CA1510: Use 'ArgumentNullException.ThrowIfNull' instead of explicitly throwing a new exception instance (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1510) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(41,9): warning CA1031: Modify 'SafeParse' to catch a more specific allowed exception type, or rethrow the exception (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1031) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(59,17): warning CA1822: Member 'Validate' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(57,17): warning CA1822: Member 'HasKey' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(33,49): warning CA1851: Possible multiple enumerations of 'IEnumerable' collection. Consider using an implementation that avoids multiple enumerations. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1851) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(33,65): warning CA1851: Possible multiple enumerations of 'IEnumerable' collection. Consider using an implementation that avoids multiple enumerations. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1851) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(33,16): warning CA1822: Member 'Twice' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(73,13): warning CA2200: Re-throwing caught exception changes stack information (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2200) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(84,46): warning CA1860: Prefer comparing 'Count' to 0 rather than using 'Any()', both for clarity and for performance (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1860) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(84,17): warning CA1822: Member 'AnyPending' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(77,16): warning CA1822: Member 'Measure' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(8,1): warning SYSLIB0014: 'ServicePointManager' is obsolete: 'WebRequest, HttpWebRequest, ServicePoint, and WebClient are obsolete. Use HttpClient instead. Settings on ServicePointManager no longer affect SslStream or HttpClient.' (https://aka.ms/dotnet-warnings/SYSLIB0014) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(3,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(8,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(13,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(19,19): warning EF1002: Method 'FromSqlRaw' inserts interpolated strings directly into the SQL, without any protection against SQL injection. Consider using 'FromSql' instead, which protects against SQL injection, or make sure that the value is sanitized and suppress the warning. [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(16,19): warning EF1003: Method 'FromSqlRaw' inserts concatenated strings directly into the SQL, without any protection against SQL injection. Consider using 'FromSql' instead, which protects against SQL injection, or make sure that the value is sanitized and suppress the warning. [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(8,59): warning CA5359: The ServerCertificateValidationCallback is set to a function that accepts any server certificate, by always returning true. Ensure that server certificates are validated to verify the identity of the server receiving requests. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca5359) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(9,35): warning CA2000: Call System.IDisposable.Dispose on object created by 'new HttpClientHandler { CheckCertificateRevocationList = false }' before all references to it are out of scope (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2000) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(6,1): warning ASP0000: Calling 'BuildServiceProvider' from application code results in an additional copy of singleton services being created. Consider alternatives such as dependency injecting services as parameters to 'Configure'. (https://aka.ms/AA5k895) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(9,20): warning CA5399: HttpClient is created without enabling CheckCertificateRevocationList (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca5399) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]

Build succeeded.

<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj : warning NU1903: Package 'SQLitePCLRaw.lib.e_sqlite3' 2.1.11 has a known high severity vulnerability, https://github.com/advisories/GHSA-2m69-gcr7-jv3q [<scratch>\run1\RollHub.sln]
<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj : warning NU1903: Package 'SQLitePCLRaw.lib.e_sqlite3' 2.1.11 has a known high severity vulnerability, https://github.com/advisories/GHSA-2m69-gcr7-jv3q
<scratch>\run1\src\RollHub.Core\OrderService.cs(23,9): warning CS4014: Because this call is not awaited, execution of the current method continues before the call is completed. Consider applying the 'await' operator to the result of the call. [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(15,28): warning CA1068: Method 'RollHub.Core.OrderService.CountPendingAsync(System.Threading.CancellationToken, System.Collections.Generic.List<int>)' should take CancellationToken as the last parameter (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1068) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(18,16): warning CA1829: Use the "Count" property instead of Enumerable.Count() (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1829) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(10,20): warning CA1849: 'File.ReadAllText(string)' synchronously blocks. Await 'File.ReadAllTextAsync(string, CancellationToken)' instead. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1849) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(29,15): warning CA2016: Forward the 'ct' parameter to the 'Delay' method or pass in 'CancellationToken.None' explicitly to indicate intentionally not propagating the token (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2016) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(15,28): warning CA1822: Member 'CountPendingAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(27,31): warning CA1822: Member 'FetchAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(21,23): warning CA1822: Member 'StartBackgroundAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(8,31): warning CA1822: Member 'ReadOrderAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(57,43): warning CA1311: Specify a culture or use an invariant version to avoid implicit dependency on current culture (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1311) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(49,41): warning CA1869: Avoid creating a new 'JsonSerializerOptions' instance for every serialization operation. Cache and reuse instances instead. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1869) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(53,31): warning CA1873: Evaluation of this argument may be expensive and unnecessary if logging is disabled (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1873) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(54,9): warning CA1873: Evaluation of this argument may be expensive and unnecessary if logging is disabled (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1873) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(48,19): warning CA1822: Member 'Serialize' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(53,9): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(53,31): warning CA2254: The logging message template should not vary between calls to 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2254) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(54,9): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(43,13): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogWarning(ILogger, Exception?, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(54,31): warning CA1727: Use PascalCase for named placeholders in the logging message template (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1727) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(57,39): warning CA1862: Prefer using 'string.Equals(string, StringComparison)' to perform a case-insensitive comparison, but keep in mind that this might cause subtle changes in behavior, so make sure to conduct thorough testing after applying the suggestion, or if culturally sensitive comparison is not required, consider using 'StringComparison.OrdinalIgnoreCase' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1862) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(57,39): warning CA1304: The behavior of 'string.ToLower()' could vary based on the current user's locale settings. Replace this call in 'OrderService.HasKey(string)' with a call to 'string.ToLower(CultureInfo)'. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1304) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(61,38): warning CA2201: Exception type System.Exception is not sufficiently specific (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2201) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(62,34): warning CA2208: Method Validate passes 'Order value must not be null' as the paramName argument to a ArgumentNullException constructor. Replace this argument with one of the method's parameter names. Note that the provided parameter name should have the exact casing as declared on the method. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2208) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(62,9): warning CA1510: Use 'ArgumentNullException.ThrowIfNull' instead of explicitly throwing a new exception instance (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1510) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(41,9): warning CA1031: Modify 'SafeParse' to catch a more specific allowed exception type, or rethrow the exception (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1031) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(59,17): warning CA1822: Member 'Validate' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(57,17): warning CA1822: Member 'HasKey' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(33,49): warning CA1851: Possible multiple enumerations of 'IEnumerable' collection. Consider using an implementation that avoids multiple enumerations. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1851) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(33,65): warning CA1851: Possible multiple enumerations of 'IEnumerable' collection. Consider using an implementation that avoids multiple enumerations. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1851) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(33,16): warning CA1822: Member 'Twice' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(73,13): warning CA2200: Re-throwing caught exception changes stack information (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2200) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(84,46): warning CA1860: Prefer comparing 'Count' to 0 rather than using 'Any()', both for clarity and for performance (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1860) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(84,17): warning CA1822: Member 'AnyPending' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(77,16): warning CA1822: Member 'Measure' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(8,1): warning SYSLIB0014: 'ServicePointManager' is obsolete: 'WebRequest, HttpWebRequest, ServicePoint, and WebClient are obsolete. Use HttpClient instead. Settings on ServicePointManager no longer affect SslStream or HttpClient.' (https://aka.ms/dotnet-warnings/SYSLIB0014) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(3,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(8,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(13,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(19,19): warning EF1002: Method 'FromSqlRaw' inserts interpolated strings directly into the SQL, without any protection against SQL injection. Consider using 'FromSql' instead, which protects against SQL injection, or make sure that the value is sanitized and suppress the warning. [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(16,19): warning EF1003: Method 'FromSqlRaw' inserts concatenated strings directly into the SQL, without any protection against SQL injection. Consider using 'FromSql' instead, which protects against SQL injection, or make sure that the value is sanitized and suppress the warning. [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(8,59): warning CA5359: The ServerCertificateValidationCallback is set to a function that accepts any server certificate, by always returning true. Ensure that server certificates are validated to verify the identity of the server receiving requests. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca5359) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(9,35): warning CA2000: Call System.IDisposable.Dispose on object created by 'new HttpClientHandler { CheckCertificateRevocationList = false }' before all references to it are out of scope (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2000) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(6,1): warning ASP0000: Calling 'BuildServiceProvider' from application code results in an additional copy of singleton services being created. Consider alternatives such as dependency injecting services as parameters to 'Configure'. (https://aka.ms/AA5k895) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(9,20): warning CA5399: HttpClient is created without enabling CheckCertificateRevocationList (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca5399) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
    46 Warning(s)
    0 Error(s)

Time Elapsed 00:00:02.40
```

</details>

<details>
<summary>Unique analyzer positions, build 1 (44)</summary>

```text
OrderService.cs(10,20): warning CA1849
OrderService.cs(15,28): warning CA1068
OrderService.cs(15,28): warning CA1822
OrderService.cs(18,16): warning CA1829
OrderService.cs(21,23): warning CA1822
OrderService.cs(23,9): warning CS4014
OrderService.cs(27,31): warning CA1822
OrderService.cs(29,15): warning CA2016
OrderService.cs(33,16): warning CA1822
OrderService.cs(33,49): warning CA1851
OrderService.cs(33,65): warning CA1851
OrderService.cs(41,9): warning CA1031
OrderService.cs(43,13): warning CA1848
OrderService.cs(48,19): warning CA1822
OrderService.cs(49,41): warning CA1869
OrderService.cs(53,31): warning CA1873
OrderService.cs(53,31): warning CA2254
OrderService.cs(53,9): warning CA1848
OrderService.cs(54,31): warning CA1727
OrderService.cs(54,9): warning CA1848
OrderService.cs(54,9): warning CA1873
OrderService.cs(57,17): warning CA1822
OrderService.cs(57,39): warning CA1304
OrderService.cs(57,39): warning CA1862
OrderService.cs(57,43): warning CA1311
OrderService.cs(59,17): warning CA1822
OrderService.cs(61,38): warning CA2201
OrderService.cs(62,34): warning CA2208
OrderService.cs(62,9): warning CA1510
OrderService.cs(73,13): warning CA2200
OrderService.cs(77,16): warning CA1822
OrderService.cs(8,31): warning CA1822
OrderService.cs(84,17): warning CA1822
OrderService.cs(84,46): warning CA1860
Program.cs(6,1): warning ASP0000
Program.cs(8,1): warning SYSLIB0014
Program.cs(8,59): warning CA5359
Program.cs(9,20): warning CA5399
Program.cs(9,35): warning CA2000
ShopContext.cs(13,21): warning CA1050
ShopContext.cs(16,19): warning EF1003
ShopContext.cs(19,19): warning EF1002
ShopContext.cs(3,21): warning CA1050
ShopContext.cs(8,21): warning CA1050
```

</details>

## Triage

Applied to the positions from build 1.

| Bucket | Warning (build 1 position) | Action |
|---|---|---|
| Fix now | CA1849 `OrderService.cs(10,20)`: synchronous `File.ReadAllText` in an async method | Changed to `await File.ReadAllTextAsync(path, ct)` |
| Fix now | CA2200 `OrderService.cs(73,13)`: `throw ex;` | Changed to `throw;` |
| Fix now | EF1002 `ShopContext.cs(19,19)`: interpolated `FromSqlRaw` | Changed to `FromSql` with the interpolated string |
| Fix now | EF1003 `ShopContext.cs(16,19)`: concatenated `FromSqlRaw` | Changed to `FromSql` with an interpolated string |
| Suppress, reason stated | CA1031 `OrderService.cs(41,9)`: bare `catch` in `SafeParse` | `[SuppressMessage("Design", "CA1031", Justification = "Parser boundary: malformed input must yield an empty string, not an exception.")]` |
| Backlog | CA2016: `Delay` call that does not forward the token | Not changed. Forwarding the token changes cancellation behavior, so the user decides |
| Backlog | CS4014: unawaited call (compiler warning) | Not changed. Awaiting may change the method's contract |
| Backlog | CA2000 `Program.cs(9,35)`: object not disposed | Not changed. See the note below |
| Backlog | CA5359 `Program.cs(8,59)` and CA5399 `Program.cs(9,20)`: certificate validation | Not changed. Security rules, suppressed only on the user's decision |
| Backlog | CA1068 `OrderService.cs(15,28)`: `CancellationToken` is not the last parameter | Not changed. A parameter-order change breaks callers |
| Backlog | CA2201 `OrderService.cs(61,38)` and CA2208 `OrderService.cs(62,34)`: `new Exception(...)` and an `ArgumentNullException` given a message as the parameter name | Not changed. Both change an exception type or its parameter name or message |
| Backlog | CA1848 `OrderService.cs(43,13)`, `(53,9)`, `(54,9)`: logger calls instead of `LoggerMessage` delegates | Not changed. Touches every logger call site |
| Backlog | CA2254 `OrderService.cs(53,31)` and CA1727 `OrderService.cs(54,31)`: an interpolated log template and a lower-case placeholder name | Not changed. Both change the log template or the property name that reaches the log sink |
| Backlog | CA1829 `(18,16)`, CA1851 `(33,49)` and `(33,65)`, CA1860 `(84,46)`, CA1862 `(57,39)`, CA1869 `(49,41)`, all in `OrderService.cs` | Not changed. Performance-only changes. CA1862 also changes how the comparison treats culture |
| Backlog | ASP0000 `Program.cs(6,1)`: `BuildServiceProvider()` called during registration | Not changed. Removes a startup call; the user decides |
| Backlog | Other IDs (19 positions) | Not changed. This skill cites no rule for them |

The first record of this triage had no row for the 15 cited positions in the six backlog rows from CA1068 to ASP0000. They were assigned a bucket afterwards, from `references/triage.md`, and no code changed. Build 2 is unaffected. The 44 build-1 positions are 4 fix now, 1 suppressed and 39 backlog (20 cited and 19 other).

Note on CA2000 at `Program.cs(9,35)`: the handler is passed to `HttpClient`. The Microsoft `HttpClient` constructor page, fetched during this rollout, says the client disposes a handler passed to it. That suggests a false positive for this code, but no suppression was written. The user decides.

## Build 2: after triage

Same command, run in the same folder after the triage edits.

Result: `Build succeeded.`, 41 Warning(s), 0 Error(s), Time Elapsed 00:00:02.05.

- 39 unique analyzer positions: 20 for the cited IDs and 19 for other IDs.
- The 2 NU1903 advisories are unchanged.

Compared by ID count, not by raw line number, exactly five positions were removed, one each:

| ID | Build 1 position | Removed by |
|---|---|---|
| CA1849 | `OrderService.cs(10,20)` | Fix |
| CA2200 | `OrderService.cs(73,13)` | Fix |
| EF1002 | `ShopContext.cs(19,19)` | Fix |
| EF1003 | `ShopContext.cs(16,19)` | Fix |
| CA1031 | `OrderService.cs(41,9)` | Suppression |

No other ID count changed.

Raw line numbers in `OrderService.cs` differ between the two logs. The added `using System.Diagnostics.CodeAnalysis;` line moves every later line down by one, and the `[SuppressMessage]` line moves the lines below it down by one more. A line-by-line diff of the two lists is therefore misleading.

<details>
<summary>Full log, build 2 (sanitized)</summary>

```text
<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj : warning NU1903: Package 'SQLitePCLRaw.lib.e_sqlite3' 2.1.11 has a known high severity vulnerability, https://github.com/advisories/GHSA-2m69-gcr7-jv3q [<scratch>\run1\RollHub.sln]
<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj : warning NU1903: Package 'SQLitePCLRaw.lib.e_sqlite3' 2.1.11 has a known high severity vulnerability, https://github.com/advisories/GHSA-2m69-gcr7-jv3q
<scratch>\run1\src\RollHub.Core\OrderService.cs(24,9): warning CS4014: Because this call is not awaited, execution of the current method continues before the call is completed. Consider applying the 'await' operator to the result of the call. [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(16,28): warning CA1068: Method 'RollHub.Core.OrderService.CountPendingAsync(System.Threading.CancellationToken, System.Collections.Generic.List<int>)' should take CancellationToken as the last parameter (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1068) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(19,16): warning CA1829: Use the "Count" property instead of Enumerable.Count() (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1829) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(9,31): warning CA1822: Member 'ReadOrderAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(30,15): warning CA2016: Forward the 'ct' parameter to the 'Delay' method or pass in 'CancellationToken.None' explicitly to indicate intentionally not propagating the token (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2016) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(16,28): warning CA1822: Member 'CountPendingAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(34,65): warning CA1851: Possible multiple enumerations of 'IEnumerable' collection. Consider using an implementation that avoids multiple enumerations. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1851) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(34,49): warning CA1851: Possible multiple enumerations of 'IEnumerable' collection. Consider using an implementation that avoids multiple enumerations. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1851) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(34,16): warning CA1822: Member 'Twice' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(51,41): warning CA1869: Avoid creating a new 'JsonSerializerOptions' instance for every serialization operation. Cache and reuse instances instead. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1869) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(22,23): warning CA1822: Member 'StartBackgroundAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(45,13): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogWarning(ILogger, Exception?, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(28,31): warning CA1822: Member 'FetchAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(50,19): warning CA1822: Member 'Serialize' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(59,43): warning CA1311: Specify a culture or use an invariant version to avoid implicit dependency on current culture (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1311) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(63,38): warning CA2201: Exception type System.Exception is not sufficiently specific (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2201) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(64,34): warning CA2208: Method Validate passes 'Order value must not be null' as the paramName argument to a ArgumentNullException constructor. Replace this argument with one of the method's parameter names. Note that the provided parameter name should have the exact casing as declared on the method. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2208) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(64,9): warning CA1510: Use 'ArgumentNullException.ThrowIfNull' instead of explicitly throwing a new exception instance (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1510) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(55,31): warning CA1873: Evaluation of this argument may be expensive and unnecessary if logging is disabled (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1873) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(56,9): warning CA1873: Evaluation of this argument may be expensive and unnecessary if logging is disabled (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1873) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(55,9): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(59,39): warning CA1862: Prefer using 'string.Equals(string, StringComparison)' to perform a case-insensitive comparison, but keep in mind that this might cause subtle changes in behavior, so make sure to conduct thorough testing after applying the suggestion, or if culturally sensitive comparison is not required, consider using 'StringComparison.OrdinalIgnoreCase' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1862) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(55,31): warning CA2254: The logging message template should not vary between calls to 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2254) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(56,9): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(56,31): warning CA1727: Use PascalCase for named placeholders in the logging message template (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1727) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(61,17): warning CA1822: Member 'Validate' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(59,39): warning CA1304: The behavior of 'string.ToLower()' could vary based on the current user's locale settings. Replace this call in 'OrderService.HasKey(string)' with a call to 'string.ToLower(CultureInfo)'. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1304) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(59,17): warning CA1822: Member 'HasKey' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(86,46): warning CA1860: Prefer comparing 'Count' to 0 rather than using 'Any()', both for clarity and for performance (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1860) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(86,17): warning CA1822: Member 'AnyPending' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(79,16): warning CA1822: Member 'Measure' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(8,1): warning SYSLIB0014: 'ServicePointManager' is obsolete: 'WebRequest, HttpWebRequest, ServicePoint, and WebClient are obsolete. Use HttpClient instead. Settings on ServicePointManager no longer affect SslStream or HttpClient.' (https://aka.ms/dotnet-warnings/SYSLIB0014) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(3,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(13,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(8,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(8,59): warning CA5359: The ServerCertificateValidationCallback is set to a function that accepts any server certificate, by always returning true. Ensure that server certificates are validated to verify the identity of the server receiving requests. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca5359) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(9,35): warning CA2000: Call System.IDisposable.Dispose on object created by 'new HttpClientHandler { CheckCertificateRevocationList = false }' before all references to it are out of scope (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2000) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(6,1): warning ASP0000: Calling 'BuildServiceProvider' from application code results in an additional copy of singleton services being created. Consider alternatives such as dependency injecting services as parameters to 'Configure'. (https://aka.ms/AA5k895) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(9,20): warning CA5399: HttpClient is created without enabling CheckCertificateRevocationList (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca5399) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]

Build succeeded.

<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj : warning NU1903: Package 'SQLitePCLRaw.lib.e_sqlite3' 2.1.11 has a known high severity vulnerability, https://github.com/advisories/GHSA-2m69-gcr7-jv3q [<scratch>\run1\RollHub.sln]
<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj : warning NU1903: Package 'SQLitePCLRaw.lib.e_sqlite3' 2.1.11 has a known high severity vulnerability, https://github.com/advisories/GHSA-2m69-gcr7-jv3q
<scratch>\run1\src\RollHub.Core\OrderService.cs(24,9): warning CS4014: Because this call is not awaited, execution of the current method continues before the call is completed. Consider applying the 'await' operator to the result of the call. [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(16,28): warning CA1068: Method 'RollHub.Core.OrderService.CountPendingAsync(System.Threading.CancellationToken, System.Collections.Generic.List<int>)' should take CancellationToken as the last parameter (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1068) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(19,16): warning CA1829: Use the "Count" property instead of Enumerable.Count() (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1829) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(9,31): warning CA1822: Member 'ReadOrderAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(30,15): warning CA2016: Forward the 'ct' parameter to the 'Delay' method or pass in 'CancellationToken.None' explicitly to indicate intentionally not propagating the token (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2016) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(16,28): warning CA1822: Member 'CountPendingAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(34,65): warning CA1851: Possible multiple enumerations of 'IEnumerable' collection. Consider using an implementation that avoids multiple enumerations. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1851) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(34,49): warning CA1851: Possible multiple enumerations of 'IEnumerable' collection. Consider using an implementation that avoids multiple enumerations. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1851) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(34,16): warning CA1822: Member 'Twice' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(51,41): warning CA1869: Avoid creating a new 'JsonSerializerOptions' instance for every serialization operation. Cache and reuse instances instead. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1869) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(22,23): warning CA1822: Member 'StartBackgroundAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(45,13): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogWarning(ILogger, Exception?, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(28,31): warning CA1822: Member 'FetchAsync' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(50,19): warning CA1822: Member 'Serialize' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(59,43): warning CA1311: Specify a culture or use an invariant version to avoid implicit dependency on current culture (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1311) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(63,38): warning CA2201: Exception type System.Exception is not sufficiently specific (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2201) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(64,34): warning CA2208: Method Validate passes 'Order value must not be null' as the paramName argument to a ArgumentNullException constructor. Replace this argument with one of the method's parameter names. Note that the provided parameter name should have the exact casing as declared on the method. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2208) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(64,9): warning CA1510: Use 'ArgumentNullException.ThrowIfNull' instead of explicitly throwing a new exception instance (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1510) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(55,31): warning CA1873: Evaluation of this argument may be expensive and unnecessary if logging is disabled (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1873) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(56,9): warning CA1873: Evaluation of this argument may be expensive and unnecessary if logging is disabled (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1873) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(55,9): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(59,39): warning CA1862: Prefer using 'string.Equals(string, StringComparison)' to perform a case-insensitive comparison, but keep in mind that this might cause subtle changes in behavior, so make sure to conduct thorough testing after applying the suggestion, or if culturally sensitive comparison is not required, consider using 'StringComparison.OrdinalIgnoreCase' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1862) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(55,31): warning CA2254: The logging message template should not vary between calls to 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2254) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(56,9): warning CA1848: For improved performance, use the LoggerMessage delegates instead of calling 'LoggerExtensions.LogInformation(ILogger, string?, params object?[])' (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1848) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(56,31): warning CA1727: Use PascalCase for named placeholders in the logging message template (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1727) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(61,17): warning CA1822: Member 'Validate' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(59,39): warning CA1304: The behavior of 'string.ToLower()' could vary based on the current user's locale settings. Replace this call in 'OrderService.HasKey(string)' with a call to 'string.ToLower(CultureInfo)'. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1304) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(59,17): warning CA1822: Member 'HasKey' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(86,46): warning CA1860: Prefer comparing 'Count' to 0 rather than using 'Any()', both for clarity and for performance (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1860) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(86,17): warning CA1822: Member 'AnyPending' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Core\OrderService.cs(79,16): warning CA1822: Member 'Measure' does not access instance data and can be marked as static (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1822) [<scratch>\run1\src\RollHub.Core\RollHub.Core.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(8,1): warning SYSLIB0014: 'ServicePointManager' is obsolete: 'WebRequest, HttpWebRequest, ServicePoint, and WebClient are obsolete. Use HttpClient instead. Settings on ServicePointManager no longer affect SslStream or HttpClient.' (https://aka.ms/dotnet-warnings/SYSLIB0014) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(3,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(13,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\ShopContext.cs(8,21): warning CA1050: Declare types in namespaces (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca1050) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(8,59): warning CA5359: The ServerCertificateValidationCallback is set to a function that accepts any server certificate, by always returning true. Ensure that server certificates are validated to verify the identity of the server receiving requests. (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca5359) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(9,35): warning CA2000: Call System.IDisposable.Dispose on object created by 'new HttpClientHandler { CheckCertificateRevocationList = false }' before all references to it are out of scope (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca2000) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(6,1): warning ASP0000: Calling 'BuildServiceProvider' from application code results in an additional copy of singleton services being created. Consider alternatives such as dependency injecting services as parameters to 'Configure'. (https://aka.ms/AA5k895) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
<scratch>\run1\src\RollHub.Api\Program.cs(9,20): warning CA5399: HttpClient is created without enabling CheckCertificateRevocationList (https://learn.microsoft.com/dotnet/fundamentals/code-analysis/quality-rules/ca5399) [<scratch>\run1\src\RollHub.Api\RollHub.Api.csproj]
    41 Warning(s)
    0 Error(s)

Time Elapsed 00:00:02.05
```

</details>

<details>
<summary>Unique analyzer positions, build 2 (39)</summary>

```text
OrderService.cs(16,28): warning CA1068
OrderService.cs(16,28): warning CA1822
OrderService.cs(19,16): warning CA1829
OrderService.cs(22,23): warning CA1822
OrderService.cs(24,9): warning CS4014
OrderService.cs(28,31): warning CA1822
OrderService.cs(30,15): warning CA2016
OrderService.cs(34,16): warning CA1822
OrderService.cs(34,49): warning CA1851
OrderService.cs(34,65): warning CA1851
OrderService.cs(45,13): warning CA1848
OrderService.cs(50,19): warning CA1822
OrderService.cs(51,41): warning CA1869
OrderService.cs(55,31): warning CA1873
OrderService.cs(55,31): warning CA2254
OrderService.cs(55,9): warning CA1848
OrderService.cs(56,31): warning CA1727
OrderService.cs(56,9): warning CA1848
OrderService.cs(56,9): warning CA1873
OrderService.cs(59,17): warning CA1822
OrderService.cs(59,39): warning CA1304
OrderService.cs(59,39): warning CA1862
OrderService.cs(59,43): warning CA1311
OrderService.cs(61,17): warning CA1822
OrderService.cs(63,38): warning CA2201
OrderService.cs(64,34): warning CA2208
OrderService.cs(64,9): warning CA1510
OrderService.cs(79,16): warning CA1822
OrderService.cs(86,17): warning CA1822
OrderService.cs(86,46): warning CA1860
OrderService.cs(9,31): warning CA1822
Program.cs(6,1): warning ASP0000
Program.cs(8,1): warning SYSLIB0014
Program.cs(8,59): warning CA5359
Program.cs(9,20): warning CA5399
Program.cs(9,35): warning CA2000
ShopContext.cs(13,21): warning CA1050
ShopContext.cs(3,21): warning CA1050
ShopContext.cs(8,21): warning CA1050
```

</details>

## Dedupe

The counts above use this command on the saved log (file name only, not full path):

```bash
grep -oE '[^\\/]+\([0-9]+,[0-9]+\): warning [A-Z]+[0-9]+' build-run1.log | sort -u
```

It drops the directory. It is valid here because no two files in the fixture share a name. A real solution must dedupe on the full path. This run did not do that.

## Probe table

Each probe is a copy of the fixture with a different analysis setting. The "Summary" column counts the warnings printed at the end of the build, including the two NU1903 lines. "Unique" counts analyzer positions, excluding NU1903.

| Output | Setting | Summary | Unique | Cited IDs printed |
|---|---|---|---|---|
| `out-none-explicit` | `-p:AnalysisMode=None` on the command line | 7 | 5 | ASP0000, CS4014, EF1002, EF1003 (4 IDs) |
| `out-none` | No mode argument. This was a `Default` build, not a `None` build | 8 | 6 | ASP0000, CA2200, CS4014, EF1002, EF1003 (5 IDs) |
| `out-default` | `Default` | 8 | 6 | ASP0000, CA2200, CS4014, EF1002, EF1003 (5 IDs) |
| `out-ec-default` | `Default` in props, plus the six-line block (CA1031, CA1849, CA2000, CA5399, CA1851, CA2100) | 14 | 12 | ASP0000, CA1031, CA1849, CA1851 (2 positions), CA2000, CA2200, CA5399, CS4014, EF1002, EF1003 (10 IDs). CA2100 not printed |
| `out-recommended` | `Recommended` in props | 40 | 38 | 17 IDs |
| `out-all` | `-p:AnalysisMode=All` on the command line; no props, no `.editorconfig` | 60 | 58 | 22 IDs |
| `out-ec-all` | `All` in props, plus `.editorconfig` with `dotnet_analyzer_diagnostic.severity = none` and `dotnet_diagnostic.CA1822.severity = none` | 46 | 44 | 18 IDs. ASP0000, CA2200, EF1002 and EF1003 not printed |
| `out-incr` | `All`. Build run without `--no-incremental`, right after a `--no-incremental` build | 2 | 0 | none |
| `out-baseline` | Setup without the EF Core provider package | Build failed: 2 errors, CS1061 | not counted | excluded |

Each summary total equals the unique count plus the 2 NU1903 lines.

## Observations

- **Bulk entries conflict with the Microsoft page.** `out-ec-all` dropped ASP0000, CA2200, EF1002 and EF1003, all on by default, after a bulk `dotnet_analyzer_diagnostic.severity = none`. The Microsoft configuration-options page says bulk entries are ignored when `AnalysisMode` enables all rules. CA1002, enabled only by `All`, still printed at two positions. That fits the page's other sentence, that a bulk entry "only affects rules that are enabled by default". The skill writes no bulk entries, so no step depends on this.
- **An explicit `warning` turns on a rule the mode leaves off.** Under `Default`, `out-ec-default` printed CA1031, CA1849, CA2000, CA5399 and CA1851 once each had an ID line.
- **Never printed in any setting:** CA1827, and CA2100 even with an explicit `warning` line.
- **A project file overrides `Directory.Build.props`.** In `probe-csproj`, a copy of the fixture, `Directory.Build.props` sets `AnalysisMode` to `Recommended` and `RollHub.Core.csproj` sets it to `Default`. This was a property evaluation, not a build: `dotnet msbuild <project> -getProperty:AnalysisMode -nologo` returned `Default` for `RollHub.Core` and `Recommended` for `RollHub.Api`, which has no project-level value. It was run twice, once during the rollout and once again afterwards, with the same result.
- **Incremental builds.** `out-incr` printed no CA warnings after a `--no-incremental` build. The cause was not inspected. Every recorded build uses `--no-incremental`.
- **Suppression scope.** A `SuppressMessage` attribute on the method `SafeParse` removed CA1031 in build 2. Only this rule and this placement were checked.
- **EF Core fixes.** `FromSql` with an interpolated string compiled in build 2. Whether the generated SQL is parameterized was not checked against a database.
