# Report template

```markdown
# License exit report: <solution name>

**Date:** <today>
**SDK used:** <dotnet --version output, or "not run">
**Projects:** <n> surveyed

## License sources fetched

| Package | URL | Fetched | Quote |
|---|---|---|---|

## Exposure

| Package | Resolved version | Constraint (`file:line`) | Status | Parent (if transitive) |
|---|---|---|---|---|

Status is one of: Exposed now, Upgrade trap, Pinned safely, Transitive only.

## Dependency-bot rules

<`file:line` of any rule that would cross a threshold, or "None found".>

## Configured license keys

<Location only — never the value — or "None found".>

## Decisions (user's answers, verbatim)

| Package | Answer |
|---|---|

## Baseline (before)

`<command>`: exit <code>; <n> passed, <n> failed, <n> skipped. TRX: `<path>`.

## Characterization tests added

<File, what it pins, result against the old library.>

## Writes made

<Every file changed, per package, after approval.>

## After migration

`<command>`: exit <code>; <n> passed, <n> failed, <n> skipped. TRX: `<path>`.

## Gate result

<Per package: passed, or the list of differences — test name, before, after.>

## Assertion changes in rewritten tests

<Any change in what is asserted, by file. "None" if none.>

## Regressions

<Tests that passed before and fail after, with the failure message. "None" if none.>

## Could not verify

<License claims that could not be confirmed live, library behaviors not covered by the docs fetched.>

## Not checked

<Everything not run, and why.>
```

Fill every field from the actual run. A field with nothing to report says "None," not silence.
