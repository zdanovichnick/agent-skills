# Review checks

Select checks relevant to the actual change; do not impose a new architecture.

## Schemes and middleware

Trace default authenticate/challenge schemes, policy-selected schemes and forwarding selectors. Consider overlapping cookie, bearer and API-key inputs, absent credentials and explicit scheme restrictions. Token parsing alone does not authenticate a principal. Inspect issuer, audience, signature and lifetime validation without revealing secrets. Distinguish authentication failure from permission denial and framework-specific redirect behavior.

Check middleware order and endpoint routing in the actual hosting model. A successful login or populated ClaimsPrincipal is not proof that the endpoint enforces authorization.

## Effective policy

Combine group/controller/action metadata, fallback/default policies, RequireAuthorization, AllowAnonymous and custom filters. Explicitly anonymous endpoints may be intentional. Trace multiple requirements and handler success/failure behavior: a handler that does not succeed is not always an explicit failure, and another handler may satisfy the same requirement. Check whether an exception path becomes an allow decision.

Review claim type mapping, value casing, missing identifiers and permission-key versus permission-ID resolution. Compare bypass role/token-type configuration before and after. Confirm bypasses require a trusted authenticated identity and retain any required resource or tenant constraints.

## Tenant/resource boundary

Follow the tenant or owner identifier from authenticated claims to resource lookup and filtering. A route/header value is user-controlled unless validated against trusted context. Endpoint permission and resource ownership are separate checks. Inspect cache keys for tenant/user separation when permission caching changes. A UI visibility rule does not protect a server endpoint.

## Evidence

Separate changed behavior from pre-existing problems. Check both legitimate access and rejection cases. Quote only minimal sanitized code necessary to explain a finding. Record inaccessible projects, external policy stores, generated endpoints and unavailable baseline revisions as limits.

Official starting points (verify the version applicable to the project):
- https://learn.microsoft.com/aspnet/core/security/authorization/policies
- https://learn.microsoft.com/aspnet/core/security/authentication/policyschemes
- https://learn.microsoft.com/aspnet/core/security/authorization/resourcebased
- https://learn.microsoft.com/aspnet/core/security/authorization/limitingidentitybyscheme
