# DotnetPilot: TDD for .NET

Test-driven development for .NET 10 with xUnit, WebApplicationFactory, Testcontainers and NSubstitute.

Contains 10 skills, 3 agents (`dnp-tdd-developer-easy`, `dnp-tdd-developer-hard`, `dnp-architect`), 2 commands (`dotnet:tdd`, `dotnet:run-tests`) and 3 knowledge files, plus optional Roslyn MCP integration. Entry command: `tdd`.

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
