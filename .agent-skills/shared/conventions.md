---
name: repo-conventions
description: Repo-wide rules that apply to every file in this monorepo, regardless of which service you're editing. Always read this alongside the service-specific skill file.
---

# Skill: Repo-wide conventions

> Applies to: `**` (every path in the monorepo)

## Role

Defines repository-wide constraints for security, testing, errors, secrets,
scope, delivery, and decision explanations. These rules apply beneath every
service-specific skill and override generic advice when they conflict.

Read this **in addition to** whichever service/package-specific skill file
applies to the path you're editing.

This file is the canonical source for repository-wide security, secret,
testing, error-handling, and delivery expectations. Service skills should add
only framework- or service-specific guidance, or an explicit local exception.

---

## Branches, Commits & PRs

- **Branch naming**: `<project><code-or-id>-<description>` (`project+code+description` format):
  - Example: `proj01-docs`, `proj01-refactor-backend-auth`
- **Commit messages**: Keep commits short, concise, and focused:
  - Conventional types: `feat:`, `fix:`, `chore:`, `refactor:`, `test:`, `docs:`
  - Scope the commit with the service name when touching a single service:
    `feat(backend): add user search endpoint`
    `refactor(frontend-web): modularize pages`
- One logical change per commit; don't mix unrelated services in one commit.
- PR titles follow the same convention as commits.

---

## Environment variables & secrets

- Never hardcode secrets, credentials, or environment-specific URLs inline.
- Read config from the service's own mechanism:
  - **Backend** → `application.yml` / `application-local.yml`, injected via `@Value` or `@ConfigurationProperties`
  - **Frontend web** → `.env` / `import.meta.env` (Vite), never committed to git
  - **AI services** → environment variables, never hard-coded in Python files
- Document every new env var in that service's `.env.example` (or equivalent)
  so the next developer knows it exists.

## Framework versions & compatibility

- Detect exact framework, runtime, library, and tool versions from consuming
  project manifests, build files, and lockfiles before choosing version-sensitive
  APIs, configuration, templates, or commands. Report versions and compatibility
  assumptions before implementation.
- **Missing or ambiguous version:** stop and ask which target to support. Do
  not infer it from memory, a global installation, an undated README, or the
  newest release.
- **Conflicting versions:** identify the conflicting declarations and explain
  the risk; stop and ask which governs rather than choosing silently.
- **Exact detected version:** report it and proceed with compatible guidance
  without redundant confirmation.
- **Upgrade, downgrade, or replacement:** obtain explicit approval before
  changing framework or runtime versions. Document migration impact,
  verification, and rollback.
- **Documentation conflict:** surface the disagreement with repository evidence,
  label the documentation claim unverified, and resolve the conflict or obtain
  confirmation of the target before proceeding.

These scenarios apply to Spring Boot, Java, React, Vite, Node, and any other
version-sensitive framework, runtime, library, or build tool. Framework skills
add manifests, version semantics, official sources, and component-specific gates.

## Client-side storage security

- Do not store passwords, session IDs, JWTs, refresh tokens, API keys, payment
  data, or sensitive personal/business data in client-accessible browser
  storage.
- Treat client-side storage as readable and modifiable by the client. It is not
  a security or authorization boundary.
- Do not treat encrypting client-side storage as a complete security solution.
  The key may also be accessible to client code, so encryption requires an
  explicit threat model, key-management design, and review.
- Clear temporary sensitive data when it is no longer needed.

---

## Testing

- New logic needs a corresponding test in the service's established test
  location, mirroring the source path where practical (for example,
  `src/test/java/` for Spring Boot or `__tests__/` for React).
- Don't skip tests to "save time"; flag it explicitly if you genuinely can't add one right now.
- Choose the smallest test level that proves the changed behavior, then expand
  only when the change's blast radius crosses a boundary the smaller test cannot
  represent. Use [`testing/SKILL.md`](../testing/SKILL.md) to select the level
  and tool.
- A confirmed bug keeps a failing test as its regression guard until the fix
  lands. Do not delete, weaken, or skip a test to make delivery green; a skip
  needs a specific reason.
- Fake expensive, unreliable, credential-bound, or nondeterministic external
  services in unit and slice tests. Use integration tests only where behavior
  depends on a representative database, broker, device, or vendor contract.
- Treat a flaky test as a defect: find the cause instead of adding blanket
  retries. Quarantining one requires an owner and a recorded reason.
- Test names should read as sentences that describe the expected behaviour, not the implementation:
  - Good: `should_return_404_when_user_not_found`
  - Bad: `testGetUser`

### Verification claims

Before running a check, state the concrete behavioral claim it is meant to
prove. Prefer a direct focused test or runtime check over a broad command that
does not exercise the changed path. Expand to nearby regression checks, then
the full suite, only when the change's blast radius justifies it.

Every verification report should include:

- the claim and scope;
- the exact command or manual path;
- exit status and relevant evidence;
- for test suites, the pass, fail, and skip counts and any check that could not
  run, with its reason;
- failures, flaky checks, and remaining gaps; and
- a verdict: `CONFIRMED`, `REFUTED`, `PARTIAL`, or `INCONCLUSIVE`.

A passing suite is not proof when it did not exercise the claim. Do not repair
failures while acting only as the verifier; switch to diagnosis or
implementation when the user asks for that work.

## Feature scope

- Keep constants, types, utilities, validators, and helpers beside the feature
  or module that owns them when they have one consumer.
- Promote an item to a global/shared folder only when it is reused by another
  feature, represents a cross-cutting contract, or is intentionally app-wide.
- Check for an existing canonical shared item before creating a duplicate.
- When promoting an item, update imports and remove the old copy in the same
  change. Do not move code globally “just in case.”

---

## Error handling

- **Never swallow errors silently** — every caught exception must either be re-thrown, logged, or surfaced to the caller with context.
- **Spring Boot**: return a consistent error shape via `GlobalExceptionHandler` (see `spring-boot/spring-boot.md`).
- **Frontend web**: surface errors via the shared error-boundary / toast pattern, not raw `console.error` or silent no-ops.
- **AI services**: log the exception with full traceback; return a structured error response (HTTP 4xx/5xx with a JSON body).

---

## Cross-service changes

- If a change spans more than one service/package, call that out explicitly in your PR description.
- Read each affected service's skill file, not just the one you started in.
- Integration points (shared API contracts, shared types) must be agreed on and documented before implementation starts.

---

## Dependency additions

Do not add a new third-party package, library, or dependency without
explicit user approval, even to solve a simple problem. Before proposing
one:

1. Check whether an existing dependency already covers the need.
2. If a new dependency seems necessary, name it explicitly in the
   implementation plan (per the Change-control workflow) and state why
   existing dependencies don't cover the case — do not add it silently as
   part of a larger approved change.

---

## Code review bar

Before marking any task as done or opening a PR, verify:

1. Complete the [Definition of done](#definition-of-done), with no lint or
   formatter warnings and no test regressions.
2. No secrets or hardcoded config values introduced.
3. No new code duplicates existing logic — checked before writing.
4. Relevant skill file's checklist completed.

When reporting review findings, inspect the actual diff and surrounding flow,
then order findings by severity. Each finding should include the file and line,
the evidence that makes it concrete, and the impact. Use `Question` for an
unresolved concern rather than presenting speculation as a defect. A review
does not silently implement its own fixes.

## Definition of done

Before delivery, run the repository-appropriate formatter, linter, type/build
check, and tests. If a command is unavailable, report that limitation and run
the closest supported verification. For runtime-facing changes, verify the
changed behavior at runtime when the environment permits.

---

## When a skill file seems out of date

Note the discrepancy in your response or PR rather than silently following
outdated instructions — these files should stay accurate. Open a follow-up
task to update the skill file.

## Decision explanations

Apply the [Decision and recommendation format](../INDEX.md#decision-and-recommendation-format).
