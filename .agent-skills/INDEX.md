# Agent Skill Index

This file is the canonical source for repository-specific agent guidance in `flux-kb-agent`.
`AGENTS.md`, `GEMINI.md`, and `CLAUDE.md` at the repository root are discovery adapters that point here.

## Instruction loading and precedence

- Read this file before planning or changing repository files.
- Follow explicit user instructions first, then these repository rules.
- If another loaded instruction conflicts with this file, report the conflict
  before making a change.
- If you cannot determine which instruction files were loaded, say so and
  continue only with read-only investigation until the user confirms.

## Change-control workflow

For any request that may write, edit, delete, rename, generate, or format
repository files:

1. Inspect the relevant files and identify the applicable skill rules.
2. Present a concrete implementation plan in the conversation before making
   any modification.
3. **Plan approval:** stop and wait for the user to explicitly approve that
   plan. This approval authorizes only the stated scope; it is not approval of
   the eventual result.
4. Modify only the approved files and scope.
5. Run the smallest relevant checks, then prepare a separate post-change
   review report:
   - **List changed files:** a bulleted list of every file modified,
     created, or deleted.
   - **Summarize the diff:** briefly explain what logic changed in each
     file.
6. **Post-change review approval:** ask the user to review and test the
   changed files (for example, by running the CLI/tests locally or checking the
   IDE diff). Do not commit, push, or begin the next task until the user
   explicitly approves the reviewed result.
7. On approval, proceed to the next approved step. Do not commit or push
   unless explicitly requested. If the user reports a break or denies the
   result, fix it within the approved scope or pause for a new decision.

### Granular change proposals

When a plan touches multiple files, apply edits one file (or one logical
unit) at a time rather than all at once:

1. Propose and apply the change to a single logical unit/file.
2. Inspect the resulting diff and focused checks for that unit before moving
   to the next unit. Use any review interface provided by the current runtime
   only as a convenience; this workflow does not depend on one.
3. If a file is rejected or needs changes, do not apply the remaining planned
   files until the user says how to proceed — either fix the rejected file and
   retry, or confirm the rest of the plan still stands.
4. Do not bundle logically unrelated edits into a single file edit — if a
   file needs two independent changes, do not couple them just to save a
   round trip.

This keeps each edit meaningful: a single review should correspond to one
coherent, reviewable change, not a mix of unrelated edits in the same diff.

### Rejected-change handling

Before responding to a rejected change or planning any rollback, read
[Rejected changes and rollback](./references/rejected-changes.md) in full.
Exact-path confirmation is required before restoring tracked files or removing
new files. Rejection alone does not authorize rollback.

Read-only actions such as listing files, searching text, reading files, and
running non-mutating diagnostics do not require a plan or approval. If the
user explicitly asks only for an explanation, review, or diagnosis, do not
modify files.

Before editing, state any assumptions that could change the scope, design, or
behavior. If an ambiguity materially affects the result, ask the user instead
of guessing.

Before writing, editing, or reviewing any code, you MUST:

1. Look at the file path(s) you're about to touch.
2. Find the matching row(s) in the **Skill Map** below.
3. Read the linked skill file(s) fully before doing the task.
4. Also read [`shared/conventions.md`](./shared/conventions.md) and [`security/SKILL.md`](./security/SKILL.md) — those rules apply everywhere.
5. Evaluate the applicable entries under **Cross-cutting skills** and load those skill files as well.
6. If no row matches the path, apply [`flux-kb-agent/SKILL.md`](./flux-kb-agent/SKILL.md) and [`shared/conventions.md`](./shared/conventions.md).
7. Follow the **Change-control workflow** above before writing or editing any code.

## Completion requirements

Before declaring an approved change complete:

- verify the intended behavior with appropriate tests or checks;
- confirm no unrelated files were changed;
- mention any checks that could not be run and why;
- update relevant skill documentation when repository conventions changed.

## Skill priority and precedence

When multiple skills apply, load and apply them in this order:

1. **Repository governance** — this file and [`shared/conventions.md`](./shared/conventions.md).
2. **Project specification** — [`flux-kb-agent/SKILL.md`](./flux-kb-agent/SKILL.md).
3. **Domain implementation** — [`ai-services/ai-service.md`](./ai-services/ai-service.md) (and its RAG rule [`ai-services/rules/01-rag.md`](./ai-services/rules/01-rag.md) when touching ingestion/chunking/retrieval).
4. **Operations** — [`devops/devops.md`](./devops/devops.md) for containerization, GCP deployment, and observability.
5. **Verification and security** — [`testing/SKILL.md`](./testing/SKILL.md) and [`security/SKILL.md`](./security/SKILL.md).

Project-specific rules in [`flux-kb-agent/SKILL.md`](./flux-kb-agent/SKILL.md) override generic framework templates (such as FastAPI-specific examples in `ai-services/`) when they conflict.

## Decision and recommendation format

Before non-trivial architecture, migration, security, infrastructure, dependency,
performance, or framework recommendations, read and apply
[Decision Record Format](./references/decision-record-format.md).
For trivial changes use `Recommendation / Why / Verification`.

---

## Skill Map

| Repo path (glob) | Applies when... | Skill file(s) to read |
|---|---|---|
| `main.py`, `ask_bot.py`, `src/**` | Editing the pipeline entrypoint, scraper, converter, delta engine, Gemini uploader, or reporter | [`flux-kb-agent/SKILL.md`](./flux-kb-agent/SKILL.md) + [`ai-services/ai-service.md`](./ai-services/ai-service.md) |
| `tests/**` | Adding or updating unit/integration tests | [`testing/SKILL.md`](./testing/SKILL.md) + [`flux-kb-agent/SKILL.md`](./flux-kb-agent/SKILL.md) |
| `Dockerfile`, `.dockerignore`, `deploy/**` | Editing container files, GCP deployment scripts/configs, or scheduled job definitions | [`devops/devops.md`](./devops/devops.md) + [`flux-kb-agent/SKILL.md`](./flux-kb-agent/SKILL.md) |
| `**` (any path) | Any repository change (commits, env vars, secrets, outbound HTTP, errors, testing rules) | [`shared/conventions.md`](./shared/conventions.md) + [`security/SKILL.md`](./security/SKILL.md) |

> Keep this table sorted by specificity: more specific paths above, generic fallbacks below. When multiple rows match, read all matching skill files.

## Cross-cutting skills

| Trigger | Skill file to read |
|---|---|
| Choosing test levels, mocking external APIs, or writing verification suites | [`testing/SKILL.md`](./testing/SKILL.md) |
| Handling API keys/secrets, outbound HTTP requests, input sanitization, or GCS permissions | [`security/SKILL.md`](./security/SKILL.md) |
| RAG chunking, embedding, vector-store ingestion, or grounding verification | [`ai-services/rules/01-rag.md`](./ai-services/rules/01-rag.md) |
| Container standards, secrets injection, or daily job observability | [`devops/rules/02-containers.md`](./devops/rules/02-containers.md) + [`devops/rules/06-observability.md`](./devops/rules/06-observability.md) |

---

## Folder layout

See [Folder layout](./references/folder-layout.md) for the general `.agent-skills` structure reference (note that this repository intentionally includes only the subset of skills needed for `flux-kb-agent`).
