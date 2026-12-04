# Testing standards: unit, integration, and end-to-end

## Sources

- Playwright, [Best practices](https://playwright.dev/docs/best-practices) and [Writing tests](https://playwright.dev/docs/writing-tests). Use role, text, and test-ID locators. Use web-first assertions that retry. Give each test its own browser context. Do not use fixed waits. Check the official page for the current API.
- Playwright best-practice guides (secondary): forbid `test.only` in CI, run tests in parallel and in shuffled order to find order dependence, keep test data controlled.
- Test pyramid, from Software Engineering at Google. Most tests are unit tests, fewer are integration tests, and the fewest are end-to-end tests. Not checked online in this release.

## Rules for the reviewer

1. **Test each acceptance criterion.** Every criterion in spec section 5 has at least one test at the level it names.
2. **Test at the lowest level that proves the requirement.** Use unit tests for rules, integration tests for contracts (spec 6.3), and end-to-end tests for user flows.
3. **Write end-to-end tests against the user's path.** Start at the page or client the user uses. Sign in through the form, not through a hidden API, unless the spec says otherwise.
4. **Use stable locators.** Prefer role, label, and test ID. Avoid CSS paths and generated class names.
5. **Use web-first waits.** Assert on visible state with retrying assertions. Never sleep for a fixed time.
6. **Isolate each test.** Each test creates its own data, uses its own browser context, and cleans up. No test depends on another test's result or order.
7. **Run the suite in parallel and in random order** when the spec's test method allows it. Report any test that fails only in one order.
8. **Capture evidence on failure.** Save a trace, a screenshot, and the console output for each failing end-to-end test.
9. **Record flaky tests.** A test that passes on retry is reported as flaky. Its status is a user decision: fix, quarantine, or accept. The agent does not hide it.
10. **Do not weaken tests.** Never delete or skip an approved test to make a task pass. Ask the user.
11. **Record the commands and exit codes.** A PASS needs exit code 0 for every test case. The verdict comes from the exit code, not from the model's reading of the output.

## Verdicts

- PASS: the test ran and exited with 0.
- FAIL: the test ran and exited with a non-zero code. Name the test, file, and line.
- BLOCKED: the test could not run. Name the reason, such as a missing service or a missing tool.
