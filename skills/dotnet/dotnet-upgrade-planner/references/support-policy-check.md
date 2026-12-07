# Support-policy check (live)

Never recite a remembered EOL date. The .NET support lifecycle changes every November with each new major release, and a date that was six months away when last read can be imminent or past by the time this skill runs again.

## What to fetch

Fetch the current Microsoft .NET support-policy page (as of this writing, `https://dotnet.microsoft.com/platform/support/policy/dotnet-core`; if it has moved, `WebSearch` for ".NET support policy lifecycle" and use the result from `microsoft.com` or `learn.microsoft.com`). Read the live table, not a cached memory of it.

## What to record

For the current TFM, the requested target, and every LTS/STS version in between:

- Release type (LTS or STS — even-numbered major versions are LTS, odd-numbered are STS, per Microsoft's naming convention, but confirm against the live page rather than assuming the pattern holds for a version not yet seen).
- End-of-support date.
- Whether it is already out of support, or how much runway is left, measured from the date this run actually happens (not the date this reference file was written).

## The near-EOL rule

If the user's requested target — or the nearest LTS, when no target was named — has less than about three months of support left as of the live-fetched date, say so explicitly and recommend the next LTS instead, with its own live-fetched EOL date as the reason. Do not silently substitute a different target; state the finding and let the user decide, since they may have a reason (a dependency, a deadline) to go to the near-EOL version anyway.

## Citing the check

Every report that uses this step states: the URL fetched, the date the fetch happened, and the specific EOL dates relied on, quoted from the page. "Checked Microsoft's support page" with no date or figures is not a citation.
