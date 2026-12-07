---
name: dotnet-api-contract-guard
description: Review ASP.NET Core HTTP API changes for backward compatibility using before/after source or OpenAPI documents. Use for breaking API changes, DTO contract diffs, JSON payload compatibility, or pre-release client compatibility checks. Excludes NuGet binary compatibility, database migrations and general security audits.
license: MIT
metadata:
  version: "0.1.0"
---

# .NET API Contract Guard

Produce an evidence-backed compatibility report showing which existing client requests or response consumers a change could break. Accept source revisions, a working-tree diff, or two OpenAPI documents. Repository access is sufficient for source review; runtime verification needs the project's SDK and dependencies. No external diff service or paid companion skill is required.

Example requests: "Review this ASP.NET Core PR for breaking API changes" or "Compare these two OpenAPI files for existing-client compatibility." Start from the supplied artifacts; do not require a generated schema when sufficient source evidence is already available.

## Establish the comparison

Identify the API host, baseline, candidate, supported API versions and relevant consumers. Respect the user's chosen revisions and preserve working changes. When the baseline is absent, inspect current contract risks and label them as such; do not invent a regression. Ask for a baseline only when comparison cannot proceed without it.

Read [compatibility checks](references/compatibility-checks.md). Compare externally observable routes and JSON names rather than C# symbol names. Inspect endpoint/group/controller metadata, model binding, validation, serializer configuration, custom converters and response mapping as relevant. Record target frameworks and generator versions when they affect conclusions.

For OpenAPI inputs, record document versions and resolve referenced schemas, including parameter references and composed schemas. Use local supplied references; do not automatically fetch arbitrary external reference URLs. Mark unresolved references and incomplete document groups as coverage gaps. A moved component or reordered document is not by itself a wire change. A generated schema may differ from runtime behavior: investigate the implementation before treating it as proof of runtime rejection.

## Evaluate each change from the consumer's direction

An old client must still be able to send its existing request and consume the new response. Classify each affected operation as:

- **Supported break:** a concrete previously supported request or consumer expectation no longer works, with before/after evidence. Mark whether evidence is document-based, source-inferred or executed.
- **Conditional risk:** compatibility depends on serializer settings, client code generation, strict parsing or an unverified runtime path. State the condition and how to verify it.
- **No incompatibility found in reviewed scope:** evidence supports this bounded conclusion, with remaining omissions stated.

Separate intended versioned changes from accidental breaks. A new API version is not a regression for old clients if their old route and contract remain supported. A missing test alone is a coverage gap, and an intentional breaking release can still need a migration plan.

Use [the report template](assets/compatibility-report.md). For each actionable finding include operation, before/after evidence with file:line or document pointer, a minimal old request or consumer expectation, impact, confidence and a compatibility-preserving option. Prefer retaining an alias, optional input/default, old version or response mapping over an unrelated redesign. Do not invent actual affected clients or usage counts.

Lead with the most consequential supported breaks. Merge repeated findings from a shared DTO while listing affected operations. Separate schema-only SDK regeneration changes from breaks to already deployed clients. If no supported break is found, say so without manufacturing findings to fill the template.

## Verify or repair within the request

Default to a report for a review request. If tests or fixes are requested, follow repository conventions and target the wire boundary with the same synthetic old request on both revisions. Match relevant content type, routing, binding and JSON settings; serializer-only tests cannot prove endpoint status codes. Assert public field names and statuses instead of snapshotting every generated-document byte.

Use isolated temporary checkouts or fixtures when needed without resetting the user's work. Run the existing scoped checks when authorized by the task, and report exact commands and observed outcomes. Do not start a host whose startup contacts production dependencies; use the existing isolated test setup or report that verification is blocked. Do not silently install global tools or rewrite the API contract to make a test pass.

Keep private schemas and payloads local unless sharing is requested. Use synthetic payloads and omit credentials. Report source review, executed tests, unrun scenarios and partial coverage separately; passing tests do not certify all clients. Check the relevant official documentation for version-sensitive behavior rather than assuming one framework version's defaults.
