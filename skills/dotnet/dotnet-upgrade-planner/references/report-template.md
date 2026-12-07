# Report template

```markdown
# .NET upgrade plan: <solution name>

**Hop:** <current TFM(s)> to <target TFM>
**SDK used:** <dotnet --version output>
**Projects:** <n> (<n> surveyed; <n> under "Not checked")

## Support/EOL check

- Fetched: <URL>, read <date>.
- <current TFM>: <LTS/STS>, EOL <date or "already out of support">.
- <target TFM>: <LTS/STS>, EOL <date>.
- <Near-EOL flag and recommendation, if any.>

## Breaking changes found and confirmed

For each: <category> <doc title>, <URL>, introduced in <version>: "<short quote>". Hit at `path:line` (<n> occurrences). <One line: what changes and why.>

## Checked, not applicable

<category> <doc title>, <URL>: grep pattern `<pattern>` tried, no real hit.

## Could not check

<What, and why — fetch failed, or no derivable signal.>

## Package-version diff proposed

| Package | Current | Proposed | Reason |
|---|---|---|---|

## Baseline test run (before)

`<command>`: exit <code>; <n> passed, <n> failed, <n> skipped. Log: `<path>`.

## Writes made

<Every file changed, and what changed, after approval.>

## Build and test after the bump

`<command>`: exit <code>; <result>. `<command>`: exit <code>; <n> passed, <n> failed, <n> skipped. Log: `<path>`.

## Regressions

<Tests that passed before and fail after, by name, with the failure message. "None" if none.>

## Not checked

<Everything not run, and why — no test project, a fetch that failed, a package whose version could not be confirmed.>
```

Fill every field from the actual run. A field with nothing to report says "None," not silence.
