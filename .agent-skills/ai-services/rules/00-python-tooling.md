# Rule: Python Project Tooling

> Part of: [`ai-service.md`](../ai-service.md)
> Applies to: `ai-services/**`

---

## Tooling decision

Inspect the consuming service before choosing a tool. If it already uses a
dependency manager or a documented command (`uv`, Poetry, pip-tools, or
otherwise), keep that choice; do not migrate the project without the user's
approval.

For a service with no established tooling, use [uv](https://docs.astral.sh/uv/)
as the default dependency and virtual-environment manager. If uv is unavailable,
use pip as a fallback and tell the user that the project has not adopted uv.

## Tooling not yet set up

`pyproject.toml` is the gate for Python project tooling. When it is absent:

1. Inspect the service tree, runtime files, container configuration, CI, and
   any existing dependency files for evidence of an established tool.
2. Create the project configuration, or ask the user to choose the tool, before
   running `ruff`, `mypy`, or `pytest`.
3. Report the checks as not configured; never claim that they passed when their
   configuration is absent.

For an existing scaffold, use `uv init --bare` from the service root so uv adds
project metadata without creating a new `src/` or package layout. Confirm the
Python version that the consuming project supports from its runtime, container,
or CI configuration before setting `requires-python`. Do not guess that version.

Then add application dependencies with `uv add <package>` and development tools
with `uv add --dev ruff mypy pytest`. uv maintains `uv.lock`; commit that lockfile
and do not commit `.venv`.

## Minimal `pyproject.toml`

Use this as a starting point after choosing the service name and supported Python
version. Add `requires-python` only after that version is confirmed.

```toml
[project]
name = "ai-services"
version = "0.1.0"
description = "AI service"
dependencies = []

[dependency-groups]
dev = ["ruff", "mypy", "pytest"]

[tool.ruff]
line-length = 100

[tool.mypy]
strict = true

[tool.pytest.ini_options]
testpaths = ["tests"]
```

After `pyproject.toml` exists and uv is the selected manager, run tools through
uv so they use the locked project environment:

```bash
uv run ruff format --check .
uv run ruff check .
uv run mypy app/
uv run pytest tests/ -v
```

Use the equivalent documented commands when the project already uses another
manager.

## Avoid

- Hardcoding Python dependencies with `pip install` in a Dockerfile instead of
  installing the locked project dependencies.
- Committing an independently maintained `requirements.txt` beside
  `pyproject.toml`. Generate one only when a deployment platform or external
  integration requires it (for example, `uv export`).
- Omitting the lockfile after uv has been adopted.
- Running formatter, type-checker, or test commands before their project
  configuration exists.
