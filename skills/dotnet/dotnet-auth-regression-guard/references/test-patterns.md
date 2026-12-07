# Regression test patterns

Use the repository's test runner, SDK and application factory conventions. Do not add a new test stack solely for this skill.

| Change | Useful assertion |
|---|---|
| Endpoint loses a permission policy | Authenticated user without permission cannot read the protected resource; permitted user still can. |
| Scheme selection changes | A credential valid only for another scheme cannot authorize this endpoint; intended scheme still works. |
| Tenant resolution changes | tenant-a principal cannot fetch tenant-b resource by changing route, query or header; own resource remains accessible. |
| Bypass configuration changes | Enumerate intended bypasses and ordinary identities; missing token-type/role claims do not silently gain access. |
| Claim mapping changes | Correctly mapped claims work; missing, malformed and differently named claims fail according to the contract. |

For HTTP integration tests, use WebApplicationFactory or the existing equivalent. Disable automatic redirects when asserting challenges so a login-page 200 does not conceal a redirect. Follow the host's documented response contract: cookie redirects and resource-hiding 404s may be intentional; do not force every denial to be 403.

A test authentication handler is appropriate for isolating production authorization policies. It does not validate JWT signatures, issuer, expiry or the production scheme router. Test those separately through the real authentication handler with synthetic local signing material when required. Never let test scheme registration flow into the production host.

For handlers, test the final authorization result where practical, including multiple handlers and requirements. Unit tests of helper predicates do not establish endpoint coverage. A test that fails due to a build error, missing SDK or dead database is not a demonstrated access regression.

Use disposable local data and synthetic principals. Test fixtures must not query real accounts or require production credentials. Report tests generated, compiled, executed and behaviorally verified as separate states.

Official reference:
https://learn.microsoft.com/aspnet/core/test/integration-tests
