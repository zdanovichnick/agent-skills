---
name: dotnet-tdd
description: Test-driven development for .NET 10 with xUnit, WebApplicationFactory, Testcontainers and NSubstitute, following RED-GREEN-REFACTOR. Use when asked to implement a C# feature test-first, add tests to existing code, run tests with coverage, or decide what to mock. Do not use for non-.NET code, for UI or load testing, or for reviewing architecture.
when_to_use: Implementing or changing C# code test-first, adding tests to existing code, or deciding between unit and integration tests.
license: MIT
metadata:
  version: "3.7.0"
---

# .NET TDD

Version 3.7.0 · MIT · by Nick Zdanovych · <https://github.com/zdanovichnick/dotnet-pilot>

A focused cut of DotnetPilot. Skills, agents and commands are the original files, unmodified.

## What to open

Paths are relative to this file. Read only what the task needs.

| Task | Open |
|------|------|
| Implement a feature test-first (or add tests to existing code) | `commands/dotnet/tdd.md` |
| Routine, low-risk change | `agents/dnp-tdd-developer-easy.md` |
| Ambiguous, cross-layer or high-risk change | `agents/dnp-tdd-developer-hard.md` |
| Run tests, coverage, diagnose failures | `commands/dotnet/run-tests.md` |
| Test conventions, unit vs integration, what a mock proves | `skills/testing-dotnet/SKILL.md` |
| Mirror the solution's existing naming, folders and test setup | `skills/convention-learner/SKILL.md` |

`tdd.md` picks the easy or hard agent from the task's complexity. An agent that needs a design decision stops with a
`[HALT: ...]` question; put it to the user, and read `agents/dnp-architect.md` for an architectural one.

The other skills in `skills/`, and `knowledge/`, are included because the files above link to them. Open them when a
link points there; they are not the entry point.

## With and without the Roslyn MCP server

- **Without it:** the agents use `Read`, `Grep`, `dotnet build` and `dotnet test`.
- **With it** (`dnp-roslyn`, separate install, [docs/MCP-SETUP.md](docs/MCP-SETUP.md)): `check_di_completeness`,
  `find_references`, `find_implementations` and `get_class_outline` replace text search. Register the server under the
  name `roslyn`; the agents call `mcp__roslyn__<tool>`.

## Safe use

- Build and test before and after every change; keep diffs small.
- Tests define expected behavior. Do not change a failing test to make it pass.
- Command and agent files mention `/dotnet-pilot:<category>:<name>` and `.planning/solution-map.json`. The first exists
  only in the Claude Code plugin; use the file of the same name in `commands/`. The second is an optional cache; if it is
  absent, scan the solution instead.

## Not included / not verified

- Not included: hooks (build verification, DI check), the review workflow, the statusline and the other DotnetPilot
  commands. The full package and the plugin are at the GitHub link above.
- Verified host: Claude Code only, and only as listed in `docs/COMPATIBILITY.md`.
