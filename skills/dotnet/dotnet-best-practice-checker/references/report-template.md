# Report template

Use these sections in order. Keep each finding concise and link to its rule when the report can resolve the link. Otherwise include the rule file and ID.

## Scope and method

List the scan date, project paths and target frameworks, selected review profile, and whether the review used searches or read every applicable file. Give counts for all applicable rules with `complete`, `sampled`, or `not checked` coverage. When a CLI pass ran, include the exact command, exit result, filtered analyzer IDs and distinct warning count. Trim duplicated warnings and redact sensitive literals or paths before quoting output.

## Summary

| Severity | Confirmed | Likely |
| --- | --- | --- |
| High | 0 | 0 |
| Medium | 0 | 0 |
| Low | 0 | 0 |
| Unclassified | 0 | 0 |

List up to five recommended fixes in priority order with their rule IDs. Use the counts of reported findings after grouping equivalent instances. State where incomplete coverage limits the summary.

## Findings

Group findings by severity and order them by impact within each group. Each finding needs a rule ID and short title, repo-relative `file:line`, `Confirmed` or `Likely`, redacted evidence, why it applies, and a concrete fix. For a Likely finding, name the missing fact that could resolve it. Add analyzer IDs or advisory URLs only when they support that finding. A match without contextual evidence stays a candidate.

## Checked and clean

List only rules that completed with no surviving findings.

## Coverage limits

Name rules that were skipped or sampled, with reasons. For a sampled rule state the number of distinct candidates, the number reviewed and left unreviewed, and affected projects or call shapes. Include unavailable build or advisory data and inapplicable profiles.

## Excluded candidates

Give the count and up to five representative examples with the exclusions that explain them. Skip this section if there were none.

## JSON appendix on request

Use the same grouped findings, ordering, totals and coverage as the Markdown report. Use JSON `null` for unknown line or optional command; never put raw logs or credential values in JSON.

```json
{
  "schema_version": 1,
  "summary": {"confirmed": 1, "likely": 0},
  "findings": [
    {
      "rule_id": "ASYNC-2",
      "severity": "high",
      "confidence": "confirmed",
      "locations": [{"path": "src/Orders.cs", "line": 42}],
      "evidence": "Reads Result on a Task before awaiting it.",
      "fix": "Await the Task and propagate async to the caller.",
      "analyzer_ids": []
    }
  ],
  "coverage": [
    {"rule_id": "ASYNC-2", "status": "complete", "candidates": 1, "reviewed": 1, "reason": null},
    {"rule_id": "PRJ-4", "status": "not_checked", "candidates": null, "reviewed": null, "reason": "Audit was not run."}
  ]
}
```
