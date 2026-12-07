# Usage triage

A breaking change fetched live (see `references/breaking-change-sources.md`) is a candidate, not a finding, until the repo is shown to actually use the affected API or pattern.

## Turning a doc entry into a grep pattern

Read the breaking change's description for the concrete signal: a type name, a method name, a namespace, an attribute, a configuration key, or a removed package name. Grep for that signal specifically — not for the general subsystem it lives in. For example, "the Libuv transport was removed" greps for `UseLibuv` or `Microsoft.AspNetCore.Server.Kestrel.Transport.Libuv`, not for `Kestrel` generally, which would match every ASP.NET Core project's normal startup code and produce a false hit on almost anything.

## Confirming a hit

A grep match is a lead. Read the surrounding code (10-15 lines) before counting it:

- Confirm the match is the actual API the breaking change describes, not a same-named member on an unrelated type, a comment, or a string literal.
- Confirm the code path is reachable, not dead code already behind a condition that is always false.

## Recording the result

- **Confirmed**: cite the breaking change (from `references/breaking-change-sources.md`'s citation) and the `path:line` of each real hit. This goes into the proposal in workflow step 6.
- **Checked, not applicable**: the breaking change was fetched and a grep pattern was tried, but no real hit was found. Name the pattern tried, so the check is reproducible, not just asserted.
- **Could not check**: the grep pattern could not be derived from the doc's description (too vague to turn into a signal) or the fetch itself failed. State which, and do not guess at whether the repo is affected.

## Why this matters

Flagging a breaking change the repo does not use wastes the time this skill exists to save, and it is the same failure mode as a generic dependency-bump tool that reports every theoretically possible issue instead of the ones that are actually there.
