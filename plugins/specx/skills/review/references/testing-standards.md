# Testing standards: unit, integration, and end-to-end

This file is the method for checking behavior. The verifier runs the commands the spec names, records each exit code, and reports each test case against its requirement. The method follows the Playwright best-practices guide for browser tests.

## Sources

- Playwright, [Best practices](https://playwright.dev/docs/best-practices), read 2026-12-04. Confirmed. Key sentences, quoted: "Each test should be completely isolated from another test and should run independently with its own local storage, session storage, data, cookies etc." and "By using web first assertions Playwright will wait until the expected condition is met." The page also says to test user-visible behavior rather than implementation details, to use `page.route()` for third-party responses, and to control database data.
- Playwright, [Locators](https://playwright.dev/docs/locators), read 2026-12-04. Confirmed. Key sentence, quoted: "We recommend prioritizing role locators to locate elements, as it is the closest way to how users and assistive technology perceive the page." The page calls test ids "the most resilient way of testing" and says they "is not user facing". It says CSS and XPath are "not recommended".
- Playwright best-practices page, CI section. Confirmed: traces run on the first retry in CI. The page advises against `on` because it is "very performance heavy".
- Anthropic, [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), 2025-11-26. Confirmed. The agent tested features end to end in a browser, as a human user would, and found bugs that unit tests and `curl` checks missed. The article reports that native browser dialogs could not be seen through its tool, so such bugs remained.
- Test levels and test design techniques (equivalence partitioning, boundary value analysis, decision tables, state transition). From ISO/IEC/IEEE 29119 and standard test practice. Not checked online in this release.

## 1. Test levels

| Level | Scope | Speed | Proves |
|---|---|---|---|
| Unit | One rule or function, no I/O | Milliseconds | A requirement's rule |
| Integration | One contract across a boundary: a route with its database, a service with a fake dependency | Seconds | An interface in Interfaces |
| End-to-end | One user flow in a real browser or client, through the real UI | Seconds to minutes | An acceptance criterion |
| Security | One threat or check from the threat model | Varies | A security requirement |

Write each check at the lowest level that proves the requirement. Write an end-to-end test for each user flow, because the flow is what the user sees.

## 2. Design the cases

Use the design techniques in `plan/references/planning-standards.md`, section 5.1. The verifier checks that each case has its technique recorded. A case without a technique is a weak case.

## 3. Write unit and integration tests

- Name each test with the behavior: "rejects a password of 7 characters with invalid_input".
- Use one assertion per behavior. Several assertions are fine when they describe one behavior.
- Use fixtures that create their own data. Do not share mutable state between tests.
- Fake the dependency only at its boundary. Do not fake the code under test.
- Check the failure path with the same care as the success path.
- Confirm each test can fail. Break the rule on purpose in a scratch copy and run the test. A test that still passes is wrong.

## 4. Write end-to-end tests

### 4.1 Start from the user

Each test starts where the user starts, and it ends where the acceptance criterion ends. Sign in through the form, not through a hidden API, unless the spec names the shortcut.

### 4.2 Choose locators in this order

Follow the priority in the Playwright locators guide:

1. `getByRole` with the accessible name, for buttons, links, headings, and inputs.
2. `getByLabel` for form fields.
3. `getByPlaceholder` for fields that have a placeholder and no label.
4. `getByText` for non-interactive text such as a message or a heading.
5. `getByAltText` and `getByTitle` for elements that carry those attributes.
6. `getByTestId` when the element has no accessible name and no visible text.
7. CSS or XPath only when no other locator works. Record the reason in the test.

When a role and a test id both identify the element, use the role.

### 4.3 Wait the right way

- Use web-first assertions: `await expect(locator).toBeVisible()` retries until the condition holds or the timeout ends.
- Do not use `locator.isVisible()` as an assertion. It checks once and does not wait.
- Do not use fixed sleeps or `waitForTimeout`. Wait for the state the user waits for.
- Do not use `first()`, `last()`, or `nth()` to pick an element when a locator can name it.

### 4.4 Keep the test linear

- Do not put branches or loops in a test that decide what to assert. Each test has one path.
- When a UI element may or may not appear, the spec names it, and the test handles it with an explicit step. Record that step in the test and in the spec.

### 4.5 Isolate each test

- Each test gets its own browser context. Do not share cookies or storage between tests.
- Create the data a test needs in the test or in a setup step. Remove it afterwards, or reset the test database before the run.
- Sign in once in a setup step, save the state, and reuse it.
- Use `beforeEach` for repeated setup. A little duplication is acceptable when it keeps each test clear.
- Use `page.route()` to fulfill a third-party request. Do not test the third party.

### 4.6 Run and record

- Run the end-to-end suite in parallel and in a random order when the spec allows it. Report any test that fails only in one order.
- Record a trace for each failing test. In CI, set the trace on the first retry.
- Save a screenshot and the console output for each failing test.
- Run the end-to-end check on the built application, with the command the spec names.

### 4.7 Check the feature the way a user does

The harness article reports that the agent missed defects until it tested each feature as a user would. A verifier applies the same rule:

- Start the application with the command in the spec.
- Run one basic end-to-end flow before the new tests. If it fails, the environment is broken. Report it and stop. Do not write new tests on a broken base.
- Run each acceptance criterion as a user flow.
- Record what the browser tool could not check, such as a native dialog. Put it under "Not checked".

## 5. Flaky tests

A test that passes on one run and fails on another is flaky. Flakiness is a defect.

- Report each flaky test with its failure output and the number of runs.
- Find the cause in one of these: a race between the test and the page, shared data, a fixed sleep, a time-dependent value, or a test order dependency.
- The spec's quality gate names the policy: fix, quarantine, or accept. The verifier does not choose the policy. Ask the user.
- Never delete an approved test to remove a flake. SpecX rule 9 forbids it.

## 6. Verdicts

- PASS: the command ran and exited with the expected code. The expected code is 0 unless the spec says otherwise.
- FAIL: the command ran and exited with another code. Name the test, file, and line.
- BLOCKED: the command could not run. Name the reason: a missing service, a missing tool, or a missing fixture.

The verdict comes from the exit code. The verifier's reading of the output is a note.

## 7. What to report

For each test case: the requirement ID, the technique, the command, the exit code, the result, and the evidence file for each failure. For each check that did not run, the reason.
