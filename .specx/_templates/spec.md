---
id: AUTH.LOGIN               # the folder path in upper case, joined with dots; ROOT for .specx/spec.md
title: Login
status: draft                # draft | approved | superseded
version: 1                   # bump on every approved change
parent: AUTH                 # parent spec ID; none for ROOT
depends_on: [AUTH.RBAC]      # spec IDs outside this spec's own branch of the tree
---

# AUTH.LOGIN: Login

<!--
SpecX spec format. Each feature folder holds one spec.md, like one App Router
page. Delete these comments when writing a real spec.

The bar: a spec covers one phase. A frontier model writes it; a smaller model
then builds every task from this spec and its context chain, choosing only
implementation details and logging them as assumptions. The spec states what
the system does and the technical plan for how, but not files, functions, or
code. If an implementer would have to guess a behavior, a library, a field, a
status code, an error message, or a rule, the spec is not done.

IDs: requirements <SPEC>-R#, acceptance criteria <SPEC>-AC#, decisions <SPEC>-D#,
milestones <SPEC>-M#, tasks <SPEC>-T#. Keep IDs stable; never reuse a deleted ID.
Every section stays. Where one does not apply, write "None: <reason>". Where a
parent covers it, write "Inherited: <parent ID> §<section>". Where a later phase
owns it, write "Deferred: <phase ID>".
Every technology, library, and convention named here must trace to an answered
decision (yours or a parent's) or to current code (path:line).
-->

## 1. Overview

**Purpose:** what this part of the system is for and who uses it, in two or three sentences.

**In scope:**

- …

**Out of scope:** (and which spec owns it instead)

- …

## 2. Context chain

Inherits everything in [spec.md](../spec.md).

**Overrides:** None. <!-- or: what this spec changes from a parent, and the decision that allows it -->

## 3. Current state

<!-- What exists today, observed at a named commit. Every claim cites path:line. "None: new work" if nothing exists. -->

Observed at `<commit>`.

- …

## 4. Requirements

<!--
Written in EARS. Every requirement is one testable SHALL statement:
  Ubiquitous:  THE SYSTEM SHALL <response>.
  Event:       WHEN <trigger>, THE SYSTEM SHALL <response>.
  State:       WHILE <state>, THE SYSTEM SHALL <response>.
  Unwanted:    IF <condition>, THEN THE SYSTEM SHALL <response>.
  Optional:    WHERE <feature is included>, THE SYSTEM SHALL <response>.
Include functional, security, performance, resilience, accessibility, and UI
requirements. Use numbers, not adjectives. Source: the user (with date or
decision ID) or the code (path:line).
-->

| ID | Type | Requirement | Source |
|---|---|---|---|
| AUTH.LOGIN-R1 | Functional | WHEN a user submits a valid email and password, THE SYSTEM SHALL create a session and redirect to `/dashboard`. | user, YYYY-MM-DD |

## 5. Acceptance criteria

<!-- Given/When/Then with concrete values. Each criterion names the requirements it proves and its test levels (unit, integration, e2e, security). Every requirement has at least one. -->

**AUTH.LOGIN-AC1** (R1) · e2e

- Given a verified user with a known password
- When the user signs in through the login form
- Then the browser shows `/dashboard` and the session cookie has the flags in §6.8

## 6. Design

### 6.1 Architecture

<!-- Components, what each is responsible for, and how they connect. A Mermaid diagram. -->

### 6.2 Technology

| Need | Choice | Version | Decision |
|---|---|---|---|
| Example: password hashing | None yet | — | — |

### 6.3 Interfaces

<!-- Every contract across a component boundary: routes, APIs, events, jobs, UI entry points. For each: inputs with types and rules, outputs, side effects, and every error with status, code, and message. -->

### 6.4 Data model

<!-- Every entity: fields, types, nullability, defaults, constraints, indexes, retention. Schema changes with order and rollback. -->

### 6.5 Flows

<!-- Main, alternate, and failure flows as Mermaid sequence diagrams or numbered steps. -->

### 6.6 Error handling and resilience

<!-- Every failure: cause, detection, what the user sees, what is logged, retry, timeout, idempotency. -->

### 6.7 Configuration

<!-- Every setting, environment variable, and feature flag: name, type, default, effect. -->

### 6.8 Security

<!--
Threat model (STRIDE or equivalent) for this feature. For each threat: the
mitigation and the requirement or test that proves it. Name the OWASP ASVS
version and level the feature must meet, once the user decides it. Cover
authentication, session handling, authorization (a permission table), input
validation at each trust boundary, output encoding, secrets handling, and data
exposure in logs and errors.
-->

### 6.9 Testing strategy

<!--
Test levels and their share: unit tests for rules, integration tests for each
contract in §6.3, end-to-end tests for each user flow in §5. Name the tools and
the exact commands. Describe fixtures, test data creation, and cleanup. Name the
security checks: dependency audit, secret scan, static analysis, and the
security tests that cover §6.8. Record the behavior-change test method (test
first, or another method) as an open decision until the user answers.
-->

| Level | Scope | Tool and command | Proves |
|---|---|---|---|
| Unit | Lockout count and password rules | None yet | AUTH.LOGIN-R1 |
| End-to-end | Sign-in flow in a real browser | None yet | AUTH.LOGIN-AC1 |
| Security | Rate limit and session flags | None yet | §6.8 |

### 6.10 Quality gates

<!--
Each binding gate: criterion or threshold, exact command, when it runs, and
whether failure blocks or warns. Only gates the user approved. Until approved,
the row says None and the planner asks the user.
-->

| Gate | Criterion or threshold | Exact command | Run point | Failure policy | Decision |
|---|---|---|---|---|---|
| None yet | None: ask the user before establishing a binding gate | — | — | — | — |

### 6.11 Observability

<!-- Log events with name, level, and fields (never secrets). Metrics. Alerts. -->

### 6.12 Performance and limits

<!-- Targets with numbers, quotas, sizes, pagination, caching, concurrency. -->

### 6.13 Migration and rollout

<!-- Deployment order, data migration and backfill, feature flags, rollback steps. -->

## 7. Shared with children

<!-- Like App Router's layout.tsx: everything here applies to every child spec below this folder. -->

None: no children yet.

## 8. Children

| Spec | Responsibility | Depends on | Relation |
|---|---|---|---|
| None yet | — | — | — |

## 9. Decisions

<!-- Every choice for this spec and its children. Status: open | answered | superseded. -->

None: no open decisions.

## 10. Milestones

<!-- Parts of this phase the user can run and check, in build order. Execute builds all milestones in one run. -->

| ID | Goal | Done when | Tasks |
|---|---|---|---|
| AUTH.LOGIN-M1 | A user can sign in with email and password | Signing in with a seeded user reaches `/dashboard` | AUTH.LOGIN-T1 |

## 11. Tasks

<!--
Each task has the fields below. Its row in .specx/tasks.json uses the same ID.
Steps say what to build and which design subsections it implements. They do not
prescribe code. Files is the paths the task may change, never empty, including
tests. Parallel tasks must not share files.
-->

### AUTH.LOGIN-T1: Sign in with email and password

- **Type:** feature
- **Milestone:** AUTH.LOGIN-M1
- **Covers:** AUTH.LOGIN-R1, AUTH.LOGIN-AC1
- **Depends on:** None
- **Files:** `src/server/auth/`, `tests/auth/`
- **Verification:** `<exact command>`: all tests pass

**Steps**

1. Implement sign-in following §6.5.
2. Return the errors in §6.3 exactly.

## 12. Assumptions

<!-- Implementation details chosen while building, each with its reason, and the task ID. -->

None yet.

## 13. Change log

| Version | Date | Change | Approved by |
|---|---|---|---|
| 1 | YYYY-MM-DD | Created | — |
