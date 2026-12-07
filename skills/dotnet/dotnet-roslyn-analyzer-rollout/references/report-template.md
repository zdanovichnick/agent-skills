# Report template

Copy this layout. Fill every section. Write "none" when a section is empty, so that an empty section is never mistaken for a skipped one.

```markdown
# Analyzer rollout: <solution name>

**Analyzer pass:** `dotnet build <solution> --no-incremental -nologo -v q`, with `AnalysisMode=<mode>` set in `<file>`, and `dotnet_diagnostic.<ID>.severity = warning` for the 24 cited IDs in `<.editorconfig path>`.
**SDK:** <version from `dotnet --version`, run with approval>
**Projects:** <count> (<count> run analyzers; <count> under "Not checked")

## Summary

| Measure | Before | After |
|---|---|---|
| Unique warnings, cited IDs | | |
| Unique warnings, other IDs | | |
| Fix now (open) | | 0 expected |
| Suppressed | | |
| Backlog | | |

## Fix now

- `<path>:<line>`, <ID>: <what changed>. Build line after: <none, or the warning if it remains>.

## Suppressed

- `<path>:<line>`, <ID>: <reason, exactly as written in the code>.

## Backlog

- <ID>, <count> in `<files>`: <why not now>.

## Writes made

- `<file>`: <what was written>, approved by the user on <date or message>.

## Builds run

- `<command>`: exit <code>; <unique warnings> warnings. Log: `<path>`.

## Not checked

- <item>: <reason, with the first error line if a build or restore failed>.
- Projects that do not run analyzers: <list>.
- Anything the user did not approve to run.
```

Rules for filling it in:

- Quote numbers from the saved build log, not from memory.
- Every suppression reason is the text in the code, not a paraphrase.
- A build that did not run is listed under "Not checked", never summarized as clean.
- Do not state a rollout "passed" unless the post-fix build ran and its output is in the log.
