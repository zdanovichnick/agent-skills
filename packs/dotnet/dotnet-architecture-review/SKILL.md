---
name: dotnet-architecture-review
description: Reviews a .NET solution for clean-architecture layer violations, DI registration gaps and API security issues, with optional Roslyn-backed checks. Use when asked to review architecture, project references, layering, dependency injection wiring, authentication setup or OWASP-style API risks in a C# solution. Do not use for non-.NET code, for building new features, or for reviewing EF Core migrations.
when_to_use: Reviewing a C# solution's layering, project references, DI registrations, auth configuration or API security before a release or pull request.
license: MIT
metadata:
  version: "3.7.0"
---

# .NET Architecture and Security Review

Version 3.7.0 · MIT · by Nick Zdanovych · <https://github.com/zdanovichnick/dotnet-pilot>

A focused cut of DotnetPilot. Skills, agents and commands are the original files, unmodified. Findings are reported to
you; nothing is rewired or fixed unless you ask.

## What to open

Paths are relative to this file. Read only what the task needs.

| Task | Open |
|------|------|
| Check layers, project references, package placement | `commands/quality/check-architecture.md`, then `agents/dnp-architect.md` |
| Check that constructor-injected types are registered | `agents/dnp-di-wiring-checker.md` |
| Security audit (OWASP API Top 10, secrets, auth, input validation) | `commands/quality/security-scan.md`, then `agents/dnp-security-auditor.md` |
| Layer rules and dependency direction | `skills/clean-architecture/SKILL.md` |
| JWT, Identity, OIDC, policy-based authorization | `skills/authentication/SKILL.md` and its `references/` |

The command files are numbered procedures; the agent files are the checklists they hand work to. Follow a command from
step 1; open the agent file when the command names it.

`skills/error-handling`, `skills/aspnet-api-patterns` and `skills/modern-csharp` are included only because the files
above link to them. Open them when a link points there.

## With and without the Roslyn MCP server

- **Without it:** the agents read `.csproj` files and search the source with `Read`, `Grep` and the `dotnet` CLI.
- **With it** (`dnp-roslyn`, separate install, [docs/MCP-SETUP.md](docs/MCP-SETUP.md)): `check_architecture_violations`
  (pass `style: "clean"`), `check_di_completeness`, `find_references`, `detect_circular_dependencies`,
  `find_dead_code` and `detect_antipatterns` answer from the compiler instead of from text. Register the server under the
  name `roslyn`; the agents call `mcp__roslyn__<tool>`.

## Safe use

- Treat layer violations as findings to report. Do not rewire project references, move projects or change the
  architecture style without the user's approval.
- Never write real credentials into code, config or logs.
- Command and agent files mention `/dotnet-pilot:<category>:<name>` and `.planning/solution-map.json`. The first exists
  only in the Claude Code plugin; use the file of the same name in `commands/`. The second is an optional cache; if it is
  absent, scan the solution instead. `health-check` and the other commands named under "Related" are not in this package.

## Not included / not verified

- Not included: hooks, the review workflow, the statusline and the other DotnetPilot skills, agents and commands. The full
  package and the plugin are on the same listing page and at the GitHub link above.
- Verified host: Claude Code only, and only as listed in `docs/COMPATIBILITY.md`.
