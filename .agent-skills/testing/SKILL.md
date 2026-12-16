---
name: testing
description: Select the smallest effective test level and verification tool for a change, then triage failures and report evidence. Use when deciding which tests a change needs, not for replacing the stack-specific testing rules.
---

# Testing

## Purpose and scope

Choose verification that proves the behavior a change actually affects, at the
lowest cost that still catches regressions. This skill applies to every path in
the repository. It selects the test level and the class of tool; it does not
replace the stack-specific rules in the Skill Map.

Use it when:

- a change is ready for verification and it is unclear what to run;
- a bug fix needs a regression test at the right level;
- a test fails and the cause is unknown;
- a testing tool or an end-to-end workflow must be chosen.

Do not use it to justify adding a dependency. New packages still require
approval under [shared conventions](../shared/conventions.md#dependency-additions).
Do not let it override a more specific rule for Spring Boot, React, Flutter,
Express, Kotlin, ASP.NET, Go, WinUI, or AI services.

## Workflow

1. **Classify the change.** Record the affected layer (pure logic, persistence,
   HTTP contract, web UI, mobile UI, desktop UI, cross-service boundary, AI
   response, runtime performance), whether the behavior is deterministic, and
   which dependencies cannot be faked. The affected layer, not the number of
   edited files, selects the test level.

2. **State the behavioral claim.** Write one sentence that the check must prove,
   following [verification claims](../shared/conventions.md#verification-claims).
   A check that cannot fail when the claim is false is not evidence.

3. **Pick the smallest level that proves the claim.** Walk down this list and
   stop at the first level that exercises the changed path:

   | Level | Proves |
   |---|---|
   | Type check, lint, static analysis | The code is coherent; behavior is unproven |
   | Unit | Pure logic, validation, mapping, state transitions |
   | Integration slice | Framework wiring, serialization, persistence, migrations |
   | API | Request validation, status, auth, response and error shape |
   | Component / widget | Rendering, interaction, loading, empty, error states |
   | End-to-end | A critical user journey across real layers |
   | Visual regression | Appearance changed as intended |
   | Performance | Latency, throughput, resource use under load |
   | AI evaluation | Output quality, faithfulness, tool choice, safety |

4. **Map the change to its primary test.**

   | Change | Primary test |
   |---|---|
   | Utility, validator, mapper, reducer | Unit |
   | Business rule across modules | Unit plus integration |
   | Query, transaction, migration | Integration with a representative dependency |
   | REST or GraphQL endpoint | API or framework slice test |
   | Authentication or authorization | API test, plus E2E for the critical journey |
   | Web component or client state | Component test; E2E only for a journey |
   | Mobile screen or flow | Widget test; integration test for a flow |
   | Desktop ViewModel or service | Platform-free unit test |
   | Layout, theme, typography, spacing | Visual regression, only when configured |
   | Prompt, model, RAG stage, agent, tool schema | AI evaluation against a baseline |
   | Latency, throughput, concurrency | Performance test with thresholds |
   | Versioned request or event contract | Contract test |

5. **Escalate only for a boundary.** Add a higher level when the claim crosses
   a process, network, database, device, or model boundary that the lower level
   cannot represent. Do not run E2E, visual, performance, or AI suites merely
   because they exist. Record the blast radius when a cheap test is insufficient.

6. **Discover the tool before naming it.** Inspect manifests, lockfiles, test
   directories, CI configuration, and existing fixtures. Use the framework the
   project already configures. Common choices, in no required order:

   | Need | If already configured in the project |
   |---|---|
   | Java/Kotlin unit and slice tests | JUnit 5, Mockito, Testcontainers |
   | Python unit and API tests | pytest, FastAPI TestClient or httpx |
   | JavaScript/TypeScript unit | Vitest or Jest |
   | Web end-to-end | Playwright |
   | .NET | xUnit or NUnit, `WebApplicationFactory` |
   | Go | standard `testing`, `httptest`, table-driven cases |
   | Mobile | Flutter `integration_test`, Maestro, Appium, or Detox |
   | Visual | The project's screenshot or visual-diff tool |
   | Load | The project's load-testing tool, such as k6 |
   | AI quality | The project's evaluation harness, such as promptfoo, DeepEval, or Ragas |
   | Contract | The project's consumer-driven contract tooling |

   If the project has no such tool, report the gap and propose the smallest
   option. Adding it is a separate dependency decision.

7. **Run in order, then stop.** Run the focused check first, then nearby
   regression checks, then the full suite when the blast radius justifies it.
   Report skips and unrun checks with the reason.

## Coverage notes

- **API:** cover the happy path, invalid input, missing required fields,
  authentication, authorization, not-found, duplicate data, malformed payload,
  boundary values, response schema, and server-error mapping. An HTTP 200 alone
  does not prove the contract.
- **Web:** cover loading, empty, error, and success states; keyboard and focus
  behavior; authorization-dependent rendering; and the network failure path.
  Use a journey test only for a business-critical flow.
- **Mobile:** cover launch, permissions, keyboard, rotation, background and
  foreground, restart, deep links, offline and error states. Test on a
  representative device or emulator when the claim depends on platform behavior.
- **Desktop:** test ViewModels and services without the UI framework; use the
  framework's UI test host only for tests that instantiate XAML or native
  controls. An API test does not prove that the desktop UI works.
- **Visual:** compare only when appearance is part of acceptance. A visual diff
  does not prove a calculation.
- **Performance:** measure p50, p95, and p99 latency, error rate, and throughput
  against an explicit budget, not a single average.
- **AI:** never assert exact prose. Compare against a baseline dataset, repeat
  nondeterministic checks, and separate timing or cost failures from quality
  failures. A successful request is not a correct answer.
- **Contract:** protect versioned cross-service requests and events that have
  consumers outside the changed service.

## Failure triage

When a check fails, classify the failure before changing code or assertions:

| Cause | First question | Action |
|---|---|---|
| Application bug | Does the failure reproduce through a public behavior? | Fix the cause and keep the failing test as the regression guard |
| Test bug | Does the test assert an implementation detail or a stale contract? | Correct the test, then re-run the same claim |
| Environment | Does it fail only on one machine, device, or CI image? | Record the difference; do not weaken the test to match a broken environment |
| Dependency | Did a library, service, or version change outside the diff? | Report it; pin or isolate as the project allows |
| Flaky test | Does it pass and fail without a code change? | Triage the root cause; do not add blanket retries |
| External service | Is a third party unavailable or rate-limited? | Mark the check as inconclusive and re-run when the dependency is available |
| AI nondeterminism | Is the output acceptable across repeated runs? | Compare against the baseline and threshold, not a single sample |

Never delete, skip, or weaken a test solely to make delivery green. A confirmed
bug keeps a failing test until the fix lands. A quarantined flaky test needs an
owner and a reason, and should be reported rather than silently disabled.

## Report

Use the verdict format in
[verification claims](../shared/conventions.md#verification-claims), and add the
test scope, the exact commands, the pass, fail, and skip counts, and every check
that could not run with its reason. Do not claim a suite passed when it did not
exercise the changed path.

## Failures and ambiguity

- No test infrastructure and no manifest evidence: report the gap and propose
  the smallest setup; do not invent scripts or install packages.
- Missing device, emulator, browser, credential, or external service: state the
  limitation and run the closest meaningful check. Mark the claim `PARTIAL` or
  `INCONCLUSIVE` rather than `CONFIRMED`.
- An expensive suite whose cost is unclear: ask before running it when the
  result would block delivery, or run the focused subset first.
- A conflict between this skill and a path-specific testing rule: the more
  specific rule wins; report the conflict instead of following both.

## Verification

This skill is documentation. Change it only under the repository approval gates
and run:

```sh
node scripts/validate-skills.cjs
node --test scripts/*.test.cjs
git diff --check
```

The validator checks links, anchors, frontmatter, and registration; it does not
prove that a consuming project has the tools named here.

## Related rules

- [Shared conventions](../shared/conventions.md) — repo-wide testing, verification, and dependency rules.
- [Spring Boot testing](../spring-boot/rules/08-testing.md), [React testing](../react/rules/10-testing.md), [Flutter testing](../flutter/rules/05-testing.md), [Express testing](../express/rules/05-testing-tooling.md), [Kotlin testing](../kotlin/rules/05-testing-tooling.md), [ASP.NET testing](../asp-net/rules/06-testing.md), [Go testing](../golang/rules/07-testing.md), [WinUI testing](../winui/rules/03-async-errors-testing.md), and [AI evaluation](../ai-services/rules/08-evaluation.md).
- [Security](../security/SKILL.md) — trust boundaries and abuse cases that need negative tests.
- [CI automation](../devops/rules/03-ci-automation.md) — where these checks run and what blocks promotion.
