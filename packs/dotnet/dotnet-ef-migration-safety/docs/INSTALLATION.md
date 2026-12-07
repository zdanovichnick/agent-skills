# Installation

Two situations. Only Claude Code has been tested (see [COMPATIBILITY.md](COMPATIBILITY.md)).

## 1. You got this from Agensi

Agensi serves skills to your agent through its own agent connection rather than as files, so there is nothing to copy.
Connect your agent as Agensi instructs, then ask for the task this package covers; `SKILL.md` routes to the right file.

- **Skills** are used as written.
- **Agents and commands** are instruction files the agent reads and follows. They are not registered as separate subagents
  or `/commands` in this mode.
- **Roslyn MCP** is separate and runs on your machine: see [MCP-SETUP.md](MCP-SETUP.md).
- **Not tested:** how Agensi's delivery resolves the links from `SKILL.md` to the files under `skills/`, `agents/` and
  `commands/`. If your agent cannot open them, use option 2.

## 2. You have the files (GitHub or a direct copy of the zip)

### A. Claude Code plugin (full feature set)

```
/plugin marketplace add zdanovichnick/dotnet-pilot
/plugin install dotnet-pilot@dotnet-pilot-marketplace
/reload-plugins
```

### B. Skill folder (minimal)

Place the folder containing `SKILL.md` inside a skills directory:

| Scope | Target |
|-------|--------|
| One project | `<project>/.claude/skills/dotnet-ef-migration-safety/SKILL.md` |
| All projects | `~/.claude/skills/dotnet-ef-migration-safety/SKILL.md` |

```bash
unzip dotnet-ef-migration-safety.zip -d <project>/.claude/skills/
```

A zip with `SKILL.md` at its root needs the folder created first:
`unzip dotnet-ef-migration-safety.root.zip -d <project>/.claude/skills/dotnet-ef-migration-safety`.

### C. Skills, agents and commands as separate project items (Claude Code)

Run from the folder you unzipped into:

```bash
mkdir -p <project>/.claude/skills <project>/.claude/agents <project>/.claude/commands
cp -r dotnet-ef-migration-safety/skills/*   <project>/.claude/skills/
cp    dotnet-ef-migration-safety/agents/*.md <project>/.claude/agents/
cp -r dotnet-ef-migration-safety/commands/* <project>/.claude/commands/
cp -r dotnet-ef-migration-safety/knowledge  <project>/knowledge     # skills link to knowledge/*.md
```

The `/dotnet-pilot:<category>:<name>` prefix written inside the files exists only in the plugin; use the names Claude Code
lists for the agent (`dnp-ef-migration-planner`) and the command as `dotnet:add-migration`.

## Optional: Roslyn MCP server

See [MCP-SETUP.md](MCP-SETUP.md). Register it as `roslyn`. It improves the EF model (`get_ef_models`, `get_solution_structure`).

## Uninstall

Delete the folders you copied. For the MCP tool: `dotnet tool uninstall -g DotnetPilot.Mcp.Roslyn`.
