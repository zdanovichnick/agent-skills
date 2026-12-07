# Analysis mode

The analysis mode decides which built-in .NET analyzer rules run as build warnings. Set it once, in `Directory.Build.props` at the solution root, so every project under it gets the same set.

## Values

Quoted from the Microsoft Learn "msbuild-props" page (AnalysisMode section), in increasing order of enabled rules:

| Value | Documented meaning | Observed in the rollout test |
|---|---|---|
| `None` | "All rules are disabled." | Under an explicit `-p:AnalysisMode=None`, no `CA` rule printed. ASP0000, CS4014, EF1002, EF1003 and SYSLIB0014 still printed. Not used by this skill. See `docs/VALIDATION.md`. |
| `Default` | "certain rules are enabled as build warnings" | Only the default-on rules printed. |
| `Minimum` | "More aggressive mode than `Default` mode." | Not tested. |
| `Recommended` | "More aggressive mode than `Minimum` mode." | Adds the Recommended-only rules in `analyzer-ids.md`. |
| `All` | "All rules are enabled as build warnings." | Adds rules such as CA1031, CA1849 and CA2000, plus rules outside this skill's ID list. Use it for a one-off probe, not as a standing setting. |

## Default choice: `Recommended`

Use `Recommended` for the rollout. The 24 IDs in `analyzer-ids.md` are pinned to `warning` in `.editorconfig`. That block was tested under `Default`, `Recommended` and `All`; it was not tested under `None`. The mode decides the rules that are not in that list. `All` adds broad rules that would drown the triage. In the rollout's `All` probe, examples included CA1002, CA1050, CA1062, CA1304, CA1311, CA1515, CA1822, CA2007 and CA1873. None of those is in this skill's ID list.

Change the mode only when the user asks for another one, and record the change in the report.

## Where to set it

- **`Directory.Build.props` at the solution root** (the default location):

  ```xml
  <Project>
    <PropertyGroup>
      <AnalysisMode>Recommended</AnalysisMode>
    </PropertyGroup>
  </Project>
  ```

  If the file exists, add the `PropertyGroup` inside its existing `<Project>`.

- **A project file overrides the props.** Observed in the rollout test: a project with `AnalysisMode` set to `Default` used `Default` even though `Directory.Build.props` set `Recommended`. `dotnet msbuild -getProperty:AnalysisMode` shows the effective value for one project. Survey step 1 must list every project that sets its own value, and the user decides whether to remove it.

- **`AnalysisLevel` takes precedence over `AnalysisMode`.** Microsoft's page says: "if you specify both properties, `AnalysisLevel` takes precedence over `AnalysisMode`." A project that sets `AnalysisLevel` (for example `latest-recommended`) selects its own rule set. Report it and ask before changing it.

- **`AnalysisLevel` default.** Per the same page: "If your project targets .NET 5 or later, or if you've added the AnalysisMode property, the default value is `latest`." The page gives compound forms such as `latest-all` and `9-recommended` as examples. This skill did not check the full list of allowed values. Only `AnalysisMode` is written by this skill.

- **`AnalysisMode<Category>`** (for example `AnalysisModeSecurity`) changes one rule category. A category left unset follows `AnalysisMode`. This skill does not write category values.

## Projects that do not run analyzers

Microsoft's page: .NET code quality analysis "is enabled, by default, for projects that target .NET 5 or a later version." For SDK-style projects on older target frameworks, set `<EnableNETAnalyzers>true</EnableNETAnalyzers>` in the project file, or list the project under "Not checked". This was not tested in the rollout run, which targeted net10.0 only.

Only set `EnableNETAnalyzers` after the user approves it, because it changes which warnings that project emits.
