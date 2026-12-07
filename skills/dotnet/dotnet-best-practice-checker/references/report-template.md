# Report template

Write the report in this order. Keep each finding to six lines or fewer. Do not add sections.

````markdown
# .NET best-practice report: <solution or folder name>

**Scanned:** <date>, <N> projects (<web/app/library/test counts>), <target frameworks>.
**Rules run:** <N> of 30. **Not checked:** <list with the reason, or "none">.
**Method:** <what you actually did: "Grep Find lines plus reading each hit in context", or "read all N source files", plus the CFG-1 searches>. <If the analyzer pass ran: "Analyzer pass: `dotnet build` with `AnalysisMode=All`, filtered to the IDs named in the rule files.">

## Summary

| Severity | Findings |
|---|---|
| High | <n> |
| Medium | <n> |
| Low | <n> |

<Two sentences at most: what dominates the list and what to fix first.>

## Findings

### High

**<RULE-ID> · <title>** · `path/File.cs:42` · <Confirmed | Likely>
`<the one or two lines of code, secrets replaced by ***>`
Why: <one sentence tied to this code>.
Fix: <one sentence, or a three-line diff>.

<repeat; group several hits of the same rule under one heading with a `path:line` list when the fix is identical>

### Medium
...

### Low
...

## Checked and clean

<Rule IDs that ran and produced no surviving findings, comma separated.>

## Not checked

<Rule IDs that did not run, one line each with the reason: "PRJ-4: no network", "net48 projects: separate lifecycle", and so on.>

## Hits dropped as not findings

<Count, plus up to five one-line examples with the clause that excluded them. This shows the scan was read, not just matched.>
````

## Rules for filling it in

- **Confirmed** means you read the code and it matches the rule with no "Not a finding" clause applying. **Likely** means the code matches but something you could not see decides it; say what in the `Why` line.
- Order findings inside a severity by how much damage the issue can do, then by file.
- Group repeats: one heading, a list of `path:line`, one shared fix. Never list the same fix forty times.
- Write the rule ID exactly as the index spells it. Never add a suffix (`HTTP-2b`, `CFG-1b`). When one rule has hits at different severities, repeat the same ID under each severity heading; the summary table counts headings.
- Fill the Summary table last, by counting the finding headings under each severity.
- If a rule matched more than 25 lines and you read only some, say so in the finding: "10 reviewed, N more matches of the same pattern not reviewed".
- Copy analyzer and package-advisory text exactly as the tool printed it. Do not rate or paraphrase an advisory.
- End the chat reply with the report path if you were asked to save it, or with one line offering to fix the High findings first. Do not apply any fix before the user says so.
