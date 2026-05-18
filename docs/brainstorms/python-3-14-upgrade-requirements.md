---
date: 2026-05-18
topic: python-3-14-upgrade
---

# Python 3.14 Upgrade and Dependency Floor Tidy

## Summary

Move the project from Python 3.12 to 3.14, raise ruff's `target-version`, and tighten the lower-bound declarations in `app/pyproject.toml` so they reflect what `uv.lock` already pins. No functional changes, no broad dependency upgrade sweep.

## Problem Frame

Python 3.12 is still supported and there is no failing build, advisory, or feature need forcing action today. Two unrelated forms of drift have nonetheless accumulated:

1. `.python-version` (and `pyproject.toml`'s `requires-python` / ruff `target-version`) still pin Python 3.12, which is now two releases behind. The longer the gap grows, the bigger the eventual jump and the more risk surface accumulates.
2. The lower-bound version declarations in `app/pyproject.toml` are years behind the actual lockfile — `django>=4.2` while Django 6.0.4 is locked, `pytest>=8.0` while 9.0.3 is locked, `ruff>=0.4` while 0.15.11 is locked, and similar for `django-tailwind`. The floors no longer communicate what the project actually supports, which makes them useless as documentation and dangerous if `uv.lock` is ever regenerated from scratch on another machine.

Both pains are individually small. Bundling them avoids a separate pyproject churn pass later, since the Python bump is going to touch the same file anyway.

## Requirements

**Python version bump**
- R1. `.python-version` is set to `3.14`.
- R2. `pyproject.toml`'s `requires-python` is set to `>=3.14`.
- R3. `pyproject.toml`'s `[tool.ruff].target-version` is set to `py314`.

**Dependency floor tidy**
- R4. Each direct dependency's lower bound in `pyproject.toml` is raised to the current locked major.minor (or higher when the lockfile's locked version differs only in patch). Direct deps are: `django`, `django-tailwind`.
- R5. Each dev-group dependency's lower bound is raised the same way. Dev deps are: `cookiecutter`, `pytest`, `pytest-cov`, `pytest-django`, `pytest-playwright`, `ruff`.
- R6. Floors track the locked major.minor only — no caret/upper-bound pinning, no exact-version pins.

**Validation**
- R7. After the change, `uv sync` resolves on Python 3.14 without errors.
- R8. `uv run pytest` passes with the existing coverage gate (≥90%).
- R9. `uv run ruff check .` and `uv run ruff format --check .` are clean.
- R10. `uv run python manage.py runserver` boots without exceptions, and `uv run python manage.py tailwind build` succeeds.

## Success Criteria

- A teammate cloning the repo onto a fresh machine, installing Python 3.14, and running `uv sync && uv run pytest` arrives at a green state with no manual intervention.
- A future reader can open `pyproject.toml` and see floors that honestly describe what's supported, without having to cross-reference `uv.lock`.
- The handoff to `ce-plan` is small enough that the plan is essentially: bump three version strings, regenerate the lockfile under 3.14, edit eight floor declarations, run the validation commands, commit.

## Scope Boundaries

- No `uv lock --upgrade` sweep — only the Python interpreter change re-resolves what it must.
- No review of Django 5→6 or pytest 8→9 release notes for deprecation fixes. The lockfile already moved through those bumps; if anything were broken, the existing tests would already be red.
- No new packages, no removal of existing packages, no Django settings refactor, no migration to Django 6's new static-files / app-config features.
- No CI configuration, pre-commit hooks, or tox setup (none currently exist, and this pass does not add any).
- No upper-bound pinning of dependencies (`<7` style) — floors only.
- No changes outside `app/.python-version`, `app/pyproject.toml`, and the regenerated `app/uv.lock`.

## Key Decisions

- **Python 3.14, not 3.13**: User chose the latest stable. Django 6.0 supports 3.14 and the codebase has no exotic C-extension dependencies likely to lag.
- **Floors track locked major.minor, not exact lock**: An application's `pyproject.toml` floors are documentation, not enforcement (the lockfile is enforcement). Tracking major.minor keeps them readable and avoids needless churn on every patch bump.
- **Bundle the floor tidy with the Python bump**: One pyproject change, one commit, one validation pass — versus two passes that both touch the same file.

## Dependencies / Assumptions

- Python 3.14 is installable on the developer's machine via `uv python install 3.14` (or already present). Confirm before starting the plan.
- All currently-locked direct and dev dependencies support Python 3.14 at their currently-locked major.minor. Plausible based on release dates (all locked versions post-date Python 3.14's Oct 2025 release), but `pytest-playwright` and `cookiecutter` are the most likely to need a patch bump if they don't; that is acceptable scope.
- No other developer is currently working on a branch that pins Python 3.12 in a way that would conflict on merge.
