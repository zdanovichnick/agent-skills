# Equivalence gate

A migration is complete when this gate passes. A green build is not the gate.

## Commands

- Build: `dotnet build <solution> --no-incremental -nologo -v q`
- Test with per-test results: `dotnet test <solution> --no-build -nologo -v q --logger "trx;LogFileName=<before|after>.trx" --results-directory <dir>`

Save both TRX files. Compare by fully qualified test name, not by counts.

## The gate

1. **Baseline (before any migration write).** Build, test, save `before.trx`.
2. **Characterization tests (AutoMapper and MediatR migrations).** Proposed as the first write, run against the *old* library, and green before the swap starts. They pin behavior the existing suite may not cover:
   - AutoMapper: for every mapped type pair, map one fully populated source and one source with every nullable member and every collection set to null; serialize the destination to JSON and compare against a stored golden file. The null case is the important one — see `recipe-automapper.md`.
   - MediatR: for each request type with pipeline behaviors, record the order in which behaviors and the handler run; for each notification with several handlers, record handler order and what happens when one handler throws. For each scoped dependency a handler injects, test that state from one scope is not visible in another.

   Rules for writing them:
   - Use the test framework's own asserts (`Assert.Equal`), not the assertion library being migrated, so they keep compiling unchanged across that migration.
   - Golden files come from the old library, never from hand-typing. When the golden file is missing, write `<name>.received.json` and fail; promote it after review. Record a hash of each golden file and re-check it after every migration step.
   - An isolation test must assert what *is* present in the scope under test as well as what is absent. An absence-only check passes vacuously when the scope saw nothing at all (observed: it stayed green under a captive singleton that other tests caught).
3. **After each package's migration.** Build, test, save `after.trx`; re-run the characterization tests.
4. **Compare.**
   - Every test that passed before passes after. Same names, same count.
   - No test changed from passed to skipped. A new skip is a failure of the gate.
   - Every characterization test passes against the new implementation without its golden file being edited.
   - A test that failed in the baseline and still fails is pre-existing — report it separately so it is not counted as a regression.
5. **Re-run after each fix.** A failing golden test shows only its first difference; an exception hides every difference behind it. Fix one, re-run, and expect another (observed: a null-guard fix exposed a null-versus-empty collection difference in the same golden file).

## Test files rewritten by a migration

An assertion-library migration necessarily edits test files. That is allowed only as a syntax translation: the same subject, the same expected value, the same strictness. For each rewritten file, review the diff for any change in what is asserted — a dropped assertion, a loosened comparison (strict ordering to any order, exact type to assignable type), a removed `because` clause that carried meaning. Report each such change; do not make it silently.

## Honesty rules

- Never edit a golden file, an expected value, or a skip attribute to get the gate to pass. A difference is a behavior change; report it with both outputs and let the user decide whether the new behavior is acceptable.
- "Gate passed" in the report means the saved TRX files and characterization outputs say so. A run not executed in this session is never described as passing.
- Characterization tests are kept after the migration unless the user asks to remove them; they are the evidence.
