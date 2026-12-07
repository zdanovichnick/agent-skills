---
name: dotnet-auth-regression-guard
description: Review ASP.NET Core authentication and authorization changes for access regressions and generate focused regression tests when requested. Use for changed endpoint policies, authentication schemes, permission claims, privileged bypasses or tenant boundaries. Excludes general code review and live penetration testing.
license: MIT
metadata:
  version: "0.1.0"
---

# .NET Auth Regression Guard

Determine whether a change grants unintended access or denies intended access. Default to source review. Generate or change tests only when requested. Requires repository reading; test execution requires the project's .NET SDK and test dependencies.

## Establish the contract

Identify the requested diff or before/after revisions, affected hosts, target frameworks and existing tests. Do not guess revisions or overwrite working changes. Without a baseline, label the work a current-state review rather than a proven regression. Capture intended access from requirements, existing tests and policy definitions; ask when conflicting intent affects the conclusion.

Read [review checks](references/review-checks.md) for the affected authorization surfaces. Trace registrations, middleware, endpoint/group/controller metadata, policy handlers and resource access. Inspect effective combined behavior rather than treating one attribute or missing claim as proof. Record files/endpoints inspected and omitted; partial coverage cannot establish that the application is secure.

## Compare access

Use [the access matrix](assets/access-matrix.md). Include relevant anonymous, authorized, insufficient-permission, wrong-tenant and service-credential cases. Add missing/malformed claims and configured bypass cases where they change behavior. Mark each observation as source-inferred, executed or unknown. Distinguish intended exceptions from regressions. Do not assume all administrative bypasses are defects or that all authenticated users may cross tenants.

For each finding provide severity, repository-relative file:line evidence, principal/request, expected access, observed or inferred access, reasoning and a minimal verification or fix. A missing test alone is a coverage gap. A source-based suspected path is not an executed exploit. Return CONFIRMED REGRESSION only with a supported before/after access difference; use NEEDS VERIFICATION for unresolved paths and NO REGRESSION FOUND IN REVIEWED SCOPE when justified. Summarize incomplete coverage prominently.

## Generate tests when requested

Read [test patterns](references/test-patterns.md), follow existing test conventions and keep changes focused. Prefer assertions at the boundary that would expose the defect. Keep test authentication confined to the test host. Confirm a test fails for the intended reason on the broken version and passes on the corrected version when those revisions and execution are available. Preserve real authorization policies in policy tests; separately test production token validation when relevant. State commands and results actually observed, including blocked restores or unrun cases. Never change live identity-provider settings or production access rules as part of a review.

## Privacy and output

Keep repository findings local unless the user requests sharing. Never include raw tokens, credentials, personal names, real user/tenant identifiers or private URLs in examples, screenshots or public reports. Use synthetic identifiers such as user-a and tenant-a. Do not upload repository content to outside services. For public examples, write original minimal fixtures rather than copying private code. Keep marketing copy out of technical deliverables.

No security certification, exhaustive vulnerability detection or cross-agent performance is implied. Check current official ASP.NET Core documentation for version-sensitive behavior; the reference links provide starting points.
