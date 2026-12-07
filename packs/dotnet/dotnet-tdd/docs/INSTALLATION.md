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
| One project | `<project>/.claude/skills/dotnet-tdd/SKILL.md` |
| All projects | `~/.claude/skills/dotnet-tdd/SKILL.md` |

```bash
unzip dotnet-tdd.zip -d <project>/.claude/skills/
```

A zip with `SKILL.md` at its root needs the folder created first:
`unzip dotnet-tdd.root.zip -d <project>/.claude/skills/dotnet-tdd`.

### C. Skills, agents and commands as separate project items (Claude Code)

Run from the folder you unzipped into:

```bash
mkdir -p <project>/.claude/skills <project>/.claude/agents <project>/.claude/commands
cp -r dotnet-tdd/skills/*   <project>/.claude/skills/
cp    dotnet-tdd/agents/*.md <project>/.claude/agents/
cp -r dotnet-tdd/commands/* <project>/.claude/commands/
cp -r dotnet-tdd/knowledge  <project>/knowledge     # skills link to knowledge/*.md
```

The `/dotnet-pilot:<category>:<name>` prefix written inside the files exists only in the plugin; use the names Claude Code
lists for the agents (`dnp-tdd-developer-easy`, `dnp-tdd-developer-hard`, `dnp-architect`) and the 2 commands as `dotnet:tdd` and `dotnet:run-tests`.

## Optional: Roslyn MCP server

See [MCP-SETUP.md](MCP-SETUP.md). Register it as `roslyn`. It improves DI completeness, references and class outlines (`check_di_completeness`, `find_references`, `get_class_outline`).

## Uninstall

Delete the folders you copied. For the MCP tool: `dotnet tool uninstall -g DotnetPilot.Mcp.Roslyn`.
