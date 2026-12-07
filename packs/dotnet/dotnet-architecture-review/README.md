# DotnetPilot: .NET Architecture and Security Review

Review a .NET solution for clean-architecture layer violations, DI registration gaps and API security issues.

Contains 5 skills, 3 agents (`dnp-architect`, `dnp-security-auditor`, `dnp-di-wiring-checker`) and 2 commands (`quality:check-architecture`, `quality:security-scan`), plus optional Roslyn MCP integration. Entry commands: `check-architecture`, `security-scan`.

- Entry point: [`SKILL.md`](SKILL.md)
- Install: [`docs/INSTALLATION.md`](docs/INSTALLATION.md)
- Roslyn MCP server (optional): [`docs/MCP-SETUP.md`](docs/MCP-SETUP.md)
- Host support and limits: [`docs/COMPATIBILITY.md`](docs/COMPATIBILITY.md)

## Attribution and license

DotnetPilot is © 2026 Nick Zdanovych, released under the MIT License ([`LICENSE`](LICENSE)).
Source: <https://github.com/zdanovichnick/dotnet-pilot>. This package is a focused subset of DotnetPilot: the skill, agent,
command and knowledge files are the originals, unmodified; only `SKILL.md`, `README.md`, `config/` and the `docs/` files
were written for this package. It overlaps with the full DotnetPilot package, which contains all 15 skills.

## Full plugin

Hooks (build verification, DI registration check, migration guard, commit-format check), the sharded review workflow,
the statusline and the other commands exist only in the Claude Code plugin:

```
/plugin marketplace add zdanovichnick/dotnet-pilot
/plugin install dotnet-pilot@dotnet-pilot-marketplace
```
