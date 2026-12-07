# Agent Skills

Free Agent Skills for software engineering, plus previews of planned commercial skills.

## Skill catalog

<!-- catalog:start -->

| Skill | Tier | Status | Summary |
| --- | --- | --- | --- |
| [Architecture Decision Record Generator](skills/architecture/architecture-decision-record-generator) | Free | v0.1.0 | Draft a Markdown ADR from a decision, its alternatives, and its trade-offs. |
| [AWS Cloud Cost Optimization Auditor](previews/aws-cost-optimization-auditor.md) | Pro | Planned | Review AWS cost exports and infrastructure context to prioritize savings opportunities. |
| .NET Best Practice Checker | Free | Planned | A catalog entry for a standalone .NET code and architecture review skill. |

<!-- catalog:end -->

Copy the full folder of an available free skill to your agent's skills directory or download its ZIP from [GitHub Releases](https://github.com/zdanovichnick/agent-skills/releases) after a release is tagged. Folder locations depend on the host. The [Agent Skills specification](https://agentskills.io/specification) describes the format.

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
