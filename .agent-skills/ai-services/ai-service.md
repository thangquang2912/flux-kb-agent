---
name: ai-service
description: Use this skill whenever writing, refactoring, or reviewing the Python AI and RAG pipeline (`main.py`, `ask_bot.py`, `src/**`). Enforces modular AI pipeline design, typed boundaries, RAG ingestion/retrieval hygiene, and clean separation of concerns.
---

# Skill: AI Services (Python / RAG)

> Applies to: `main.py`, `ask_bot.py`, `src/**`

## Role

Defines Python conventions for AI/RAG pipelines, including typed boundaries,
document ingestion, chunking and embedding lifecycles, grounding/citations,
security, and tests.

## Package and model decision guidance

Before adding a Python package or changing a model/embedding setting, inspect
`requirements.txt` and existing project code, compare options, and explain cost,
resource usage, operability, testing, and failure behavior. Verify
version-sensitive `google-genai` SDK behavior against official documentation.

**Read this file first.** Then read the specific rule file(s) for the task you're doing (links below).

---

## Project structure

See [`../flux-kb-agent/SKILL.md`](../flux-kb-agent/SKILL.md#module-boundaries) as
the single source of truth for the `flux-kb-agent` directory layout, module
boundaries, and environment variable contract.

---

## Rule files — read the one(s) relevant to your task

| Task you're doing                                            | Read this rule file |
|--------------------------------------------------------------|---------------------|
| Setting up Python tooling, formatting, linting, or typing    | [`rules/00-python-tooling.md`](./rules/00-python-tooling.md) |
| RAG pipeline (chunking, embedding, retrieval, generation)    | [`rules/01-rag.md`](./rules/01-rag.md) |
| Prompt, model, RAG, agent, or tool-output quality evaluation | [`rules/08-evaluation.md`](./rules/08-evaluation.md) |

---

## Verification after Python tooling is established

Read [`rules/00-python-tooling.md`](./rules/00-python-tooling.md) before
bootstrapping Python tooling. For `flux-kb-agent`, use `requirements.txt` and run
the repository's configured checks (do not claim lint or type-check passes
without configured tooling):

```bash
pytest -v
```

---

## Checklist

- [ ] Module code follows the single-responsibility boundaries in [`../flux-kb-agent/SKILL.md`](../flux-kb-agent/SKILL.md)
- [ ] All config and secrets are loaded from environment variables via `src/config.py` — never hardcoded
- [ ] All public functions have explicit type annotations
- [ ] New logic has a corresponding test in `tests/`
- [ ] RAG ingestion, chunking, and citations follow [`rules/01-rag.md`](./rules/01-rag.md)
- [ ] Prompt/RAG evaluation changes follow [`rules/08-evaluation.md`](./rules/08-evaluation.md)
- [ ] `pytest -v` (and any configured linter/formatter) passes before delivering

## Related skill files

- [`flux-kb-agent/SKILL.md`](../flux-kb-agent/SKILL.md) — canonical architecture, module layout, and constraints for this repository
- [`shared/conventions.md`](../shared/conventions.md) — repo-wide commit, testing, and error-handling rules
