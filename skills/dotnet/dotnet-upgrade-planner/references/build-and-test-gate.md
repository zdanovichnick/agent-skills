# Build and test gate

## Commands

- Build: `dotnet build <solution> --no-incremental -nologo -v q`. Use `--no-incremental` so the gate reports a result that does not depend on what ran before it in the same folder.
- Test: `dotnet test <solution> --no-build -nologo -v q` immediately after the matching build, so the test run uses exactly the binaries that build just produced, not a stale `bin/` from an earlier TFM.

## The before/after gate

1. **Baseline (workflow step 2).** On the current TFM, before any write: build, then test. Save the full output of both. A project with no test project at all is recorded as "Not checked — no test project," not skipped silently.
2. **After the approved write (workflow step 8).** On the new TFM, after the TFM/package diff and the approved breaking-change fixes are applied: build, then test again. Save the full output.
3. **Compare.** A test that passed in the baseline and fails after is a regression; report it by name, with the failure message, not just a changed pass/fail count. A test that failed in the baseline and still fails after is not a new problem this upgrade caused — say so, so it is not miscounted as a regression.

## Honesty rules

- A build that fails after the diff is applied is reported with its first error line. Do not keep changing code to chase a green build without saying, in the report, every change that was made to get there.
- Never edit a test's assertions, skip attributes, or expected values to make it pass after the bump. If the test is wrong about what the new TFM should do, that is a finding for the user to confirm, not a silent edit.
- "Tests passed" in the report means the saved output says so. A test run that was not executed in this session is never described as passing.
