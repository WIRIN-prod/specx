# Code review standard

This file is the method for the reviewer. The reviewer is a separate agent with no write rights. It reads each changed line and its context, and it reports findings with a severity. The method follows Google's engineering practices for code review.

## Sources

- Google, [Code review standard](https://google.github.io/eng-practices/review/reviewer/standard.html). Confirmed. Key rule, quoted: "In general, reviewers should favor approving a CL once it is in a state where it definitely improves the overall code health". Also: "Technical facts and data overrule opinions and personal preferences." Also: "Nit:" prefixes mark optional points.
- Google, [What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html). Confirmed. Key questions: "Does this CL do what the developer intended?", "Is the CL more complex than it should be?", "Did the developer pick good names for everything?", "Usually comments are useful when they explain why some code exists, and should not be explaining what some code is doing.", "If documentation is missing, ask for it."
- Google, [Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html). Confirmed. About 100 lines is usually reasonable. About 1000 lines is usually too large. The size judgment belongs to the reviewer.

## Part 1. The standard

1. The primary goal of review is to keep the codebase's health from declining and to improve it over time.
2. Approve a change when it definitely improves code health. Perfection is not required.
3. Do not block a change for a point that is a matter of taste. Mark such a point `nit`.
4. Do not approve a change that makes code health worse. The only exception is an emergency that the spec names.
5. Technical facts and measurements decide a disagreement. Opinions do not.
6. The style guide is the authority for style. Where no guide exists, match the surrounding code.
7. When two designs are both valid, accept the author's choice. Otherwise, decide by standard design principles.
8. When a disagreement cannot be settled from the rules, record both positions and ask the user. Do not stall the run.

## Part 2. The checklist

Work through each item for every changed file. Record a finding only when the item fails or a reviewer would need the answer.

### 2.1 Design

- Does the change fit the codebase? Does it belong in this module, or in a library?
- Do the new interactions between components make sense?
- Is the change consistent with the contracts in the spec (Interfaces section)?
- Does the change add a dependency that the spec does not name? If yes, it is a `blocker`.

### 2.2 Functionality

- Does the change do what the spec requires, for each requirement ID the task covers?
- Trace each acceptance criterion through the code. Name the line that implements each one.
- Check edge cases: empty input, the boundary values in the spec, the maximum size, and the duplicate.
- Check each error path returns the status, code, and message the spec names.
- Check concurrency: two requests on the same row, a retry after a timeout, and a shared cache. Name the locking or idempotency mechanism. A missing mechanism is a `major` finding.
- Check user-facing behavior: the text, the state after each action, and the behavior on failure.

### 2.3 Complexity

- Can a reader understand each function quickly?
- Is there a branch, abstraction, option, or extension point that no requirement uses? Report it as `minor` with the reason: speculative code.
- Is a function longer than its job requires? Name the part that can move out.

### 2.4 Tests

- Are tests included for the change? Each new behavior needs one test. Missing tests are a `major` finding.
- Would each test fail if its behavior broke? Name the mutation you would apply to check it.
- Are the assertions specific? An assertion that checks only that a value exists is a weak assertion.
- Does a test depend on another test, on the time of day, or on test order? Report it as `major`.
- Does each test trace to a requirement ID? A test without an ID is `minor`.

### 2.5 Naming

- Does each name say what the thing is or does?
- Is each name short enough to read in the context where it is used?

### 2.6 Comments

- Does each comment explain why the code exists? A comment that repeats the code is `nit`.
- Is each TODO tied to a task ID? A TODO without one is `minor`.
- Is commented-out code present? It is `minor`. Ask for removal.

### 2.7 Style and consistency

- Does the code follow the style guide the project names? A violation of the guide is `minor`.
- Does the code match nearby code? A difference that is only taste is `nit`.
- Is a formatting change mixed with a behavior change? Report it as `minor`. Ask for the formatting to be a separate commit.

### 2.8 Documentation

- If the change alters how a user builds, tests, or uses the code, is the document updated? A missing update is `minor`.
- If code is deleted, are its docs deleted too?

### 2.9 Every line

- Read each line of human-written code in the diff.
- Skim generated code and data files. Confirm the generator and its input, not every value.
- If a part is outside your competence (security, concurrency, accessibility), say so in the report, and run the matching check from `security-standards.md` or `testing-standards.md`.

### 2.10 Context

- Read the whole file that the diff changes, not only the diff.
- Check the change does not add complexity or lower test coverage for the whole module.

## Part 3. Findings

Each finding has:

- a severity: `blocker`, `major`, `minor`, or `nit`,
- a location: file and line,
- one sentence that states the defect,
- one sentence that states the fix, or a question if the reviewer does not know.

Severity meaning:

- `blocker`: the change breaks the spec, adds a dependency or interface not in the spec, or makes code health worse. The task fails review.
- `major`: a user or a later developer will meet a defect. The task fails review.
- `minor`: a defect that does not block the task. Fix it in the same task when it is cheap, or record it as a follow-up.
- `nit`: an optional point. It never blocks.

Write each finding with the prefix from the matching severity word. Do not invent a severity.

## Part 4. Good things

Name at least one thing the change does well, with its location. Praise is part of the review. It tells the author which practice to keep.

## Part 5. Output

Use the report template in `templates.md`. The result is:

- `PASS` when no `blocker` or `major` finding is open and every test case passed.
- `FAIL` when a `blocker` or `major` finding is open.
- `BLOCKED` when the review cannot run, and the reason is given.
