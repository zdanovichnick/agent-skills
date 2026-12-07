# Severity entries in `.editorconfig`

## Keys

| Key form | Scope | Notes |
|---|---|---|
| `dotnet_diagnostic.<ID>.severity` | One rule | Use this form for every rule this skill writes. |
| `dotnet_analyzer_diagnostic.category-<cat>.severity` | One category | Bulk. Applies to rules on by default; see "Bulk entries under a mode" below. |
| `dotnet_analyzer_diagnostic.severity` | All rules | Bulk. Applies to rules on by default; see "Bulk entries under a mode" below. |

Values: `error`, `warning`, `suggestion`, `silent`, `none`, `default`. Build output shows `error` and `warning` as build messages, `suggestion` only in the IDE, and `silent` and `none` not at all.

Microsoft's page states the precedence: "An entry for a category takes precedence over an entry for all analyzer rules. An entry for an individual rule by ID takes precedence over an entry for a category." Under a single file, a rule ID entry beats both bulk forms.

## Bulk entries under a mode

The Microsoft page says: "if you enable all rules by using the MSBuild properties `<AnalysisMode>` or `<AnalysisLevel>`, any bulk `dotnet_analyzer_diagnostic` options are ignored." The same page says a bulk entry "only affects rules that are enabled by default". Its `AnalysisMode` note says bulk options in the configuration file "are ignored" when code analysis is configured through MSBuild properties.

Observed in the rollout probe. `out-all.txt` is `AnalysisMode=All` on the command line, with no `.editorconfig`. `out-ec-all.txt` is `AnalysisMode=All` in `Directory.Build.props`, with an `.editorconfig` that holds `dotnet_analyzer_diagnostic.severity = none` and `dotnet_diagnostic.CA1822.severity = none`:

- ASP0000, CA2200, EF1002 and EF1003 printed in `out-all.txt` and did not print in `out-ec-all.txt`. These rules are on by default, so the bulk `none` removed them. The "ignored" sentence does not predict that.
- CA1002 printed in `out-ec-all.txt` at two positions (four raw lines). It is enabled only by `All`, so the bulk entry does not reach it. This matches "only affects rules that are enabled by default".
- CA1822 did not print. Its ID entry removed it.

The skill writes no bulk entries and writes one ID line per rule, so this conflict changes no step. Details: `docs/VALIDATION.md`.

## Turning on a rule the mode leaves off

An explicit `warning` on an ID turns that rule on, even when the mode would leave it off. Observed in the probe under `AnalysisMode=Default`: CA1031, CA1849, CA2000, CA5399 and CA1851 printed once each rule had `dotnet_diagnostic.<ID>.severity = warning`. This is how the skill brings the 24 cited IDs on in any mode.

## The block to write

Write this block into the `[*.cs]` section of the solution's `.editorconfig`. If the file does not exist, create it with only this section. If a `[*.cs]` section already exists, merge the lines into it. Do not change an existing line for the same ID without asking.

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

Do not add `root = true` unless the user asks for it. Do not add `dotnet_analyzer_diagnostic` lines.

`CS4014` is a compiler warning, not an analyzer. The line keeps it at `warning` if a parent `.editorconfig` lowers it. `CA1827` and `CA2100` did not fire in the rollout fixture; their lines are kept because the companion checker cites them.

## Suppression

Two forms, and the reason must be written in whichever one is used:

- **One site (preferred).** Put the reason next to the code, using `SuppressMessage` with `Justification`:

  ```csharp
  [SuppressMessage("Design", "CA1031", Justification = "Parser boundary: malformed input must yield an empty string, not an exception.")]
  ```

  Verified in the rollout run (see `docs/VALIDATION.md`): the CA1031 warning on `SafeParse` was printed in the setup build and absent from the build after the attribute was added.

- **Whole rule, whole solution.** Change the line to `dotnet_diagnostic.<ID>.severity = none`, with a comment line above it in the same `.editorconfig` that states the reason. Use this only after the user approves a rule-wide decision.

A reason must name the constraint that makes the rule wrong here, such as "public API contract", "boundary that must not throw" or "generated by a tool the team does not own". "False positive" alone is not a reason.
