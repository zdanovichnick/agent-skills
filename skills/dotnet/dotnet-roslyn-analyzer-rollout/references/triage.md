# Triage

Every unique warning from the build goes into exactly one bucket. Read the code around each warning first (about 15 lines). The message alone is not a reason to change code.

## Buckets

**Fix now.** The warning points at a security exposure, a blocking call inside async code, a lost stack trace, a missing cancellation hook, or a resource problem. The fix is the change the warning asks for, the method's signature already supports it, and every valid input gives the same result apart from the effect the rule targets. The fix is made in this rollout, and the rebuild must show the warning gone.

- Examples: EF1002 or EF1003 on an interpolated or concatenated `FromSqlRaw` (fix with an interpolated `FromSql`; the rollout did not check the generated SQL against a database); CA1849 on a synchronous read inside an `async` method that already takes a `CancellationToken` (fix with the async overload and the token); CA2200 on `throw ex;` (fix with `throw;`).

**Suppress with a stated reason.** The rule is correct in general, but this code is deliberately written this way, and the reason can be stated in one sentence that names the constraint. The suppression is written in code with `SuppressMessage` and `Justification`, or in `.editorconfig` only for a rule-wide decision the user approved (see `editorconfig-severities.md`).

- Examples: CA1031 on a parser boundary that must return an empty string for malformed input.
- Not a reason: "false positive", "works fine", "we always do this".

**Backlog.** The warning is real, but this rollout will not change it. It stays a warning and is listed in the report with its count and files. Use backlog for:

- a fix that changes a public contract, a method's return value, or a cancellation behavior, until the user decides;
- a change that touches many call sites (for example CA1848 across the whole codebase);
- anything the user does not want in this rollout.

Backlog items are not suppressed. Moving a backlog ID to `suggestion` hides it from the build; do that only with the user's approval, and record it.

## Decision order

1. Security (EF1002, EF1003, CA5359, CA5399): fix now when the warning's own change is local and keeps valid-input behavior (for SQL, parameterize the value). A change that alters which servers the process trusts, such as removing a certificate callback, is backlog marked "needs decision", and the user decides. Never suppress a security rule without the user's explicit decision.
2. A fix that matches the Fix-now definition: fix now.
3. A deliberate pattern with a constraint that can be named: suppress with the constraint as the reason.
4. Everything else: backlog, with the reason written in the report. This includes changes to a parameter order, an exception type or message, cancellation behavior (forwarding a token to a call that did not take one, CA2016), a fire-and-forget task (awaiting it changes when the method returns, CS4014), and performance-only changes.

## Recording each entry

For every entry in the report, write:

- the ID and `path:line`;
- the bucket;
- for fix now, what changed and the build line that shows the warning gone;
- for suppress, the reason exactly as written in code;
- for backlog, why it was not fixed now.

## Scope check after the rebuild

- Fix-now count after the rebuild must be zero. A warning that remains means the fix did not work or was misclassified; go back to step 6 of the workflow.
- Suppressed warnings must not appear in the rebuild. If one still appears, the suppression did not take effect, and the report says so.
- The backlog count after the rebuild should equal the count before, minus any entries the user moved.
