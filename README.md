# Agent Skills

Free Agent Skills for software engineering, plus previews of planned commercial skills.

## Skill catalog

<!-- catalog:start -->

| Skill | Tier | Status | Summary |
| --- | --- | --- | --- |
| [Architecture Decision Record Generator](skills/architecture/architecture-decision-record-generator) | Free | v0.1.0 | Draft a Markdown ADR from a decision, its alternatives, and its trade-offs. |
| [.NET Architecture and Security Review (pack)](packs/dotnet/dotnet-architecture-review) | Free | v3.7.0 | Review a .NET solution for layering, dependency injection, and API security issues. |
| [.NET Best Practice Checker](skills/dotnet/dotnet-best-practice-checker) | Free | v1.0.0 | Review a C# solution against 30 named code-quality rules and produce a severity-ranked report. |
| [EF Core Migration Safety (pack)](packs/dotnet/dotnet-ef-migration-safety) | Free | v3.7.0 | Create or review EF Core migrations and check generated operations for data loss. |
| [.NET TDD (pack)](packs/dotnet/dotnet-tdd) | Free | v3.7.0 | Build .NET features test-first with xUnit, WebApplicationFactory, Testcontainers, and NSubstitute. |
| [AWS Cloud Cost Optimization Auditor](previews/aws-cost-optimization-auditor.md) | Pro | Planned | Review AWS cost exports and infrastructure context to prioritize savings opportunities. |

<!-- catalog:end -->

Copy the full folder of an available free skill to your agent's skills directory or download its ZIP from [GitHub Releases](https://github.com/zdanovichnick/agent-skills/releases) after a release is tagged. For a DotnetPilot pack, follow its linked installation guide. Folder locations depend on the host. The [Agent Skills specification](https://agentskills.io/specification) describes the format.

[DotnetPilot](https://github.com/zdanovichnick/dotnet-pilot) is the companion project for .NET tooling, Roslyn, and MCP.

## Develop a skill

Use Python 3.12 or newer. [CONTRIBUTING.md](CONTRIBUTING.md) covers authoring, the catalog, packaging, and evaluation.

```console
python -m pip install -r requirements.txt
python tools/skills.py validate
python tools/skills.py catalog --check
python -m unittest discover -s tests
python tools/skills.py package --all
```

Free skills and repository tooling are available under the [MIT license](LICENSE).
