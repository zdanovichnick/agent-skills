# .NET Best Practice Checker

Review a C# solution against 44 named rules and get a severity-ranked report with file and line evidence, prioritized fixes, and coverage limits. The default review is read-only.

## What it checks

- Async and cancellation, exception handling, nullability, construction, and disposal.
- Logging, outbound HTTP resilience, TLS, credentials, cryptography, and MVC antiforgery.
- Dependency injection, EF Core query behavior and filters, and allocation patterns.
- Framework support, NuGet advisories, project settings, and test practices.

The [rule index](SKILL.md#rule-index) explains severity and links to the evidence and exceptions for each rule. Ask for a security-focused review or an opt-in performance deep dive when you need a narrower result.

## Install and use

Copy the skill folder into a skills directory supported by your agent. Keep `SKILL.md`, the references, and the example files together. For example, a Claude Code project can place the folder at `.claude/skills/dotnet-best-practice-checker/`.

> Review the web project and its referenced libraries with the .NET Best Practice Checker. Start with High-severity rules and include the JSON appendix.

The default scan reads source and configuration. Target support checks use Microsoft's public lifecycle data. Optional analyzer, formatting, and package-advisory checks require the .NET SDK and approval to run. Builds and restores can write generated files and use package feeds. Requests to apply code fixes are separate from the report.

## Review principles

Search hits are candidates. The skill reads the declaration and caller, checks project configuration, and distinguishes confirmed findings from evidence gaps. Large scans report how the sample was chosen and what remains unchecked. It omits style-only language preferences, architecture review, and performance claims without measurements.

## Validation

The [validation record](docs/VALIDATION.md) describes the reproducible search fixture and earlier Claude Code runs. The [historical example report](examples/sample-report.md) retains the original output from the 30-rule edition.

The skill is released under [MIT](LICENSE). See [the changelog](CHANGELOG.md) for version history.
