# API compatibility report

Baseline and candidate: identify revisions or supplied documents, including working changes.
Scope: hosts, operations, API versions, known consumers and configuration examined.
Evidence: document comparison, source inference and/or executed checks.
Outcome: supported breaks, conditional risks, or no incompatibility found in reviewed scope.

## Findings

For each finding record:

- Operation and consumer direction (request or response).
- Before/after evidence: file:line or document JSON pointer for both sides.
- Minimal synthetic old request or consumer expectation.
- Changed behavior, impact, evidence strength and any conditions.
- Compatibility-preserving option and focused verification.

## Verification and coverage

Commands actually run and results, including baseline/candidate differences.
Operations/files inspected; unresolved references, unavailable consumers and omitted paths.
Unrun checks with reasons. Keep planned tests distinct from observed results.

## Release choices

Describe a fix, coexistence/versioning option or migration requirement for supported breaks.
State unresolved decisions that require product or consumer-owner input, if any.
