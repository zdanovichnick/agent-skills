---
name: dotnet-ef-migration-safety
description: Creates and reviews EF Core migrations safely - targets the right DbContext, generates with the dotnet ef CLI, and checks Up() for data loss before the migration is kept. Use when asked to add, review or remove an EF Core migration, or to check a migration for DropColumn, DropTable, AlterColumn or rename-as-drop-and-add. Do not use for non-EF data access, for writing queries, or for applying migrations to a shared or production database.
when_to_use: Adding or reviewing an EF Core migration in a .NET solution, especially one with more than one DbContext.
license: MIT
metadata:
  version: "3.7.0"
---

# EF Core Migration Safety

Version 3.7.0 · MIT · by Nick Zdanovych · <https://github.com/zdanovichnick/dotnet-pilot>

A focused cut of DotnetPilot. Skills, agents and commands are the original files, unmodified.

## What to open

Paths are relative to this file. Read only what the task needs.

| Task | Open |
|------|------|
| Add a migration end to end | `commands/dotnet/add-migration.md` |
| Review a generated migration for data loss and chain problems | `agents/dnp-ef-migration-planner.md` |
| EF Core configuration, query and migration guidance | `skills/ef-core-patterns/SKILL.md` |

`add-migration.md` is a numbered procedure: pick the context, check there is something to migrate, generate with
`dotnet ef migrations add`, hand the file to the planner, review any breaking change with the user, then verify the
idempotent SQL. It ends with a commit step; confirm with the user before committing.

The other skills in `skills/`, and `knowledge/`, are included only because `ef-core-patterns` links to them. Open them
when a link points there; they are not the entry point.

## With and without the Roslyn MCP server

- **Without it:** the planner reads the DbContext and configuration files directly.
- **With it** (`dnp-roslyn`, separate install, [docs/MCP-SETUP.md](docs/MCP-SETUP.md)): `get_ef_models` and
  `get_solution_structure` report the model from the compiler. Register the server under the name `roslyn`; the agent
  calls `mcp__roslyn__<tool>`.

## Safe use

- Create migrations only with `dotnet ef migrations add`, never by hand. Pass `--context` when the solution has more than
  one `DbContext`; if unsure which, ask.
- Read `Up()` for `DropColumn`, `DropTable`, `AlterColumn` and rename-as-drop+add before keeping a migration, and read the
  generated idempotent SQL.
- Never run `dotnet ef database update` against a shared or production database without the user's explicit go-ahead.
- Do not edit existing files under `Migrations/`.
- Command and agent files mention `/dotnet-pilot:<category>:<name>` and `.planning/solution-map.json`. The first exists
  only in the Claude Code plugin; use the file of the same name in `commands/`. The second is an optional cache; if it is
  absent, scan the solution for `DbContext` classes and the project pair instead.

## Not included / not verified

- Not included: the migration-guard hook, the review workflow, the statusline and the other DotnetPilot commands. The full
  package and the plugin are at the GitHub link above.
- Verified host: Claude Code only, and only as listed in `docs/COMPATIBILITY.md`.
