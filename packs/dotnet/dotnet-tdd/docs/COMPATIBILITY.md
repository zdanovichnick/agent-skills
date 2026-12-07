# dotnet-tdd - Compatibility

Statuses: **Verified** (executed) · **Partially verified** (some of it executed) · **Untested** (no run).

Test environment: Windows 11, Claude Code 2.1.301. The test session also had the full DotnetPilot plugin installed; checks list only the unprefixed entries from the extracted package. Linux and macOS were not tested.

## By host

| Host / layout | Status | What was run | Not covered |
|---------------|--------|--------------|-------------|
| Claude Code, skill folder (`.claude/skills/dotnet-tdd/`) | **Partially verified** | Extracted the built zip into `.claude/skills/`; init event lists `dotnet-tdd`. A "implement a feature test-first" prompt made the model load the skill, read `commands/dotnet/tdd.md`, and report its first step (ask for a task description). | Executing the procedure end to end; quality of the result. |
| Claude Code, skills + agents + commands copied to `.claude/` | **Partially verified** | Init event lists `testing-dotnet`, `convention-learner`, `clean-architecture`, `ddd`, `ef-core-patterns`, `vertical-slice`, the agents `dnp-tdd-developer-easy`, `dnp-tdd-developer-hard`, `dnp-architect`, and the commands `dotnet:tdd`, `dotnet:run-tests`. | Executing any agent or command. |
| Cursor, GitHub Copilot, Codex CLI, Gemini CLI | **Untested** | Nothing. | Everything. |
| Agensi's own delivery mechanism (MCP) | **Untested** | Nothing. How it resolves the relative links from `SKILL.md` to bundled files is unknown. | Whether bundled sub-files are reachable. |

Agents and commands use Claude Code frontmatter (`model:`, `effort:`, `tools:`, `argument-hint:`). Other hosts may ignore
those keys; no alternative format is provided.

## Roslyn MCP server (`dnp-roslyn`)

Optional and separate. See [MCP-SETUP.md](MCP-SETUP.md) for the install. In the DotnetPilot test setup, install from
NuGet, `dnp-roslyn version`/`doctor`, the stdio tool list (16 tools) and one tool call (`check_architecture_violations`,
style `clean`) were run and passed. The other tools, Cursor registration, Linux and macOS were not.

## Known limits

- Plugin-only features are absent: hooks, the sharded review workflow, the statusline and the other commands.
- File contents mention `/dotnet-pilot:<category>:<name>` and `.planning/solution-map.json`; both are plugin conventions.
  `SKILL.md` explains the mapping.
- Some skills and knowledge files are included only because the entry files link to them; they overlap with the full
  DotnetPilot package.
- `dnp-roslyn` needs the .NET 10 SDK and a solution that builds.
