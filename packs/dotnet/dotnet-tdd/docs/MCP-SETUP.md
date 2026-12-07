# Roslyn MCP setup (optional)

The `dnp-roslyn` server gives agents compiler-level answers about your solution (symbols, references, DI registrations,
layer violations, EF models). Everything else in this package works without it.

Source: <https://github.com/zdanovichnick/dotnet-pilot-mcp-roslyn> · NuGet package: `DotnetPilot.Mcp.Roslyn` · license MIT.

## Requirements

- **.NET 10 SDK** (to install and run the tool, and to load your solution).
- A `.slnx` or `.sln` file. The server looks in the current directory, then walks up parent directories, preferring `.slnx`.
- The solution must build with `dotnet build`; Roslyn loads the same MSBuild projects, so restore first.

## Install

```bash
dotnet tool install -g DotnetPilot.Mcp.Roslyn
dnp-roslyn version
dnp-roslyn doctor            # run from a solution directory, or add: --solution path/to/App.slnx
```

Update with `dotnet tool update -g DotnetPilot.Mcp.Roslyn`, then restart your agent: the host starts `dnp-roslyn` as a
subprocess at session start, so a running session keeps the old binary.

## Register it with your agent

Register the server under the name **`roslyn`**. The agents in this package call tools as `mcp__roslyn__<tool>`.

### Claude Code

Either use the CLI:

```bash
claude mcp add --scope project roslyn -- dnp-roslyn
```

or copy [`config/mcp.claude-code.json`](../config/mcp.claude-code.json) to `.mcp.json` in the solution directory.
Open Claude Code from the folder that contains the solution file.

### Cursor (untested)

Copy [`config/mcp.cursor.json`](../config/mcp.cursor.json) to `.cursor/mcp.json` and replace `YourApp.slnx` with your
solution file. `${workspaceFolder}` interpolation is documented by Cursor; this configuration has **not** been run in
Cursor. See [COMPATIBILITY.md](COMPATIBILITY.md).

### Any other MCP client

`dnp-roslyn` speaks MCP over stdio (newline-delimited JSON-RPC on stdin/stdout; logs go to stderr). Command: `dnp-roslyn`.
Optional arguments: `--solution <path>`, `--verbose`. No environment variables are required.

## Tools (16)

| Group | Tools |
|-------|-------|
| Workspace | `get_solution_structure`, `reload_solution` |
| File-level | `get_class_outline`, `get_method_body` |
| Navigation | `find_symbol`, `find_references`, `find_implementations`, `find_callers` |
| DI | `find_di_registrations`, `find_di_consumers`, `check_di_completeness` |
| Architecture | `check_architecture_violations`, `detect_circular_dependencies`, `find_dead_code`, `detect_antipatterns` |
| EF Core | `get_ef_models` |

## With vs. without MCP

| Task | Without MCP | With MCP |
|------|-------------|----------|
| Skills, ADRs, templates | works | works |
| Commands (`tdd`, `scaffold`, `add-endpoint`, `run-tests`, `health-check`, ...) | works with `dotnet` CLI + text search | adds semantic lookups |
| DI completeness (`dnp-di-wiring-checker`) | text search only; may miss custom `Add*` wrappers | `check_di_completeness` |
| Layer violations (`dnp-architect`, `check-architecture`) | read `.csproj` references manually | `check_architecture_violations` |
| EF model inspection (`dnp-ef-migration-planner`) | read DbContext/configuration files | `get_ef_models` |
| Dead code, circular dependencies, antipatterns | text search | dedicated tools |

## Limits

- The first tool call loads and compiles the whole solution (the server's README quotes 10-30 s for large ones).
- `check_di_completeness` detects `Add*<T>` call patterns; registrations hidden in custom extension methods may be missed.
- Symbol names for `find_references` / `find_implementations` are case-sensitive.
- Verified in this package's validation run: `dnp-roslyn version`, `dnp-roslyn doctor`, the `tools/list` count (16), one real
  call (`check_architecture_violations` with `style: "clean"`), and Claude Code connecting to the server through
  `config/mcp.claude-code.json` and calling that tool. The other 15 tools were not exercised (see
  [COMPATIBILITY.md](COMPATIBILITY.md)).
