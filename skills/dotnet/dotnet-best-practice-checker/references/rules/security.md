# Code-level security checks

Review source and effective configuration. Record only the location, code behavior, and remediation. Keep credential values out of every output.

<a id="sec-1"></a>

<a id="sec-1"></a>
## SEC-1 · Credential literal or embedded key

**Severity:** High.

- Find `*.cs` by filename only: `(?i)\b(password|secret|apiKey|accessToken|clientSecret)\w*\s*=\s*"`
- Find `*.cs` by filename only: `-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----`

**Confirm:** classify the value as a real or plausible credential supplied to authentication, signing, or access control. Exclude obvious placeholders, scoped test data, public identifiers, and lookups from approved secret providers. Use CFG-1 for configuration and key files. Never probe whether a credential works or print its value.

**Fix:** replace the literal with a secret provider, then recommend revocation or rotation if the credential may have been exposed. Report only the symbol, path, line and `***`.

<a id="sec-2"></a>

<a id="sec-2"></a>
## SEC-2 · Weak hash or random source in a security decision

**Severity:** High for passwords, signatures, or access tokens. Low for an obsolete API with otherwise appropriate security behavior.

- Find `*.cs`: `\b(MD5|SHA1|HMACSHA1|RNGCryptoServiceProvider|Random\.Shared|new\s+Random)\b`

**Confirm:** read the caller and how it uses the result. A cache key, non-security checksum, or simulated random input is not a cryptographic finding. Distinguish obsolete `RNGCryptoServiceProvider` from predictable randomness. Document externally mandated legacy algorithms as interoperability constraints.

**Fix:** use a maintained password-hashing API for password verification, a current platform-approved hash or signature scheme for integrity or signatures, and `RandomNumberGenerator` for security-sensitive random bytes. [CA5350](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca5350) · [CA5351](https://learn.microsoft.com/en-us/dotnet/fundamentals/code-analysis/quality-rules/ca5351)

<a id="sec-3"></a>

<a id="sec-3"></a>
## SEC-3 · Cookie-authenticated MVC mutation lacks antiforgery validation

**Severity:** High when a state-changing action relies on ambient browser credentials and no equivalent validation applies.

- Find `*.cs`: `\[(HttpPost|HttpPut|HttpPatch|HttpDelete|IgnoreAntiforgeryToken|ValidateAntiForgeryToken|AutoValidateAntiforgeryToken)\b`

**Confirm:** identify the authentication scheme, the state-changing route, and effective action, controller, or global filter settings. Check whether a browser sends cookies automatically. Exclude bearer-only APIs with no ambient credentials and form handlers already protected by framework conventions or a verified equivalent. Missing an attribute on the action alone is insufficient evidence.

**Fix:** configure MVC antiforgery validation at the appropriate level and ensure forms or clients supply the token. [ASP.NET Core antiforgery](https://learn.microsoft.com/en-us/aspnet/core/security/anti-request-forgery)
