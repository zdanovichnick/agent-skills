# .NET Best Practice Checker

A skill that checks a .NET codebase against 30 named best-practice rules and writes a severity-ranked report. Each finding has a `file:line`, the offending code, a one-sentence reason and a fix. It reads code and changes nothing.

## What it checks

| Area | Rules |
|---|---|
| Async and errors | ASYNC-1 to ASYNC-4, ERR-1 to ERR-3 |
| Logging | LOG-1, LOG-2 |
| HTTP, time, resources | HTTP-1, HTTP-2, TIME-1, RES-1 |
| Dependency injection and config | DI-1 to DI-3, CFG-1 |
| EF Core | EF-1 to EF-4 |
| Performance | PERF-1 to PERF-3 |
| Project hygiene | PRJ-1 to PRJ-4 |
| Tests | TEST-1, TEST-2 |

The full list with severities is the rule index in [`SKILL.md`](SKILL.md). Every rule file gives a search pattern, a way to confirm the hit in context, a fix, and a "Not a finding" list, so a match on `.Result` after `Task.WhenAll` or on an event-handler `async void` is dropped instead of reported.

## Install

Copy this folder into a skills directory your agent reads, for example `.claude/skills/dotnet-best-practice-checker/` in a project or `~/.claude/skills/` for every project. The folder must contain `SKILL.md`.

## Use

Open a folder that contains a `.sln`, `.slnx` or `.csproj` and ask:

```
Check this .NET solution with the dotnet-best-practice-checker skill.
```

You get a report in the shape of [`examples/sample-report.md`](examples/sample-report.md). Ask for fixes afterwards, one rule at a time; the skill does not edit anything before then.

## Safe use

- The scan uses the Read and Grep tools only. It makes no network calls and sends no repository content anywhere.
- Two optional steps run `dotnet` and the skill asks first: the analyzer pass (`dotnet build`, which restores NuGet packages and writes `bin/` and `obj/`) and PRJ-4 (`dotnet list package --vulnerable`, which queries your NuGet feeds).
- Secret values are never printed. A finding gives the key name, the location and `***`.

## Requirements

- An agent host that supports Agent Skills and gives the model file read and search tools.
- The .NET SDK, only for the two optional steps above.

## Limits

- It is a text-based scan. It does not resolve types, DI lifetimes or runtime configuration, so findings that depend on those are marked `Likely` with what would settle them.
- It does not review layering or architecture, measure performance, or analyze non-.NET code.
- The rules reflect one author's judgment of common review findings. They are not Microsoft guidance and not a complete security audit.
- .NET support dates in `references/support-policy.md` were read from Microsoft's support policy page on 2026-10-17. Check the page before relying on them later.

## Tested

Tried in Claude Code 2.1.301 with the Sonnet model on one synthetic solution. Details, numbers and what was not tested are in [`docs/VALIDATION.md`](docs/VALIDATION.md). No other host or model was tried.

## License

MIT, © 2026 Nick Zdanovych. See [`LICENSE`](LICENSE).
