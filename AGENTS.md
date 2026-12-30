# Rules for agents working in this repository

This repository is public, or will be. Read `README.md` for the layout and the commands.

## Layout

- One folder per skill: `skills/<name>/`. The folder name equals `name` in its `SKILL.md`.
- Each skill has its own `README.md` (for people) and `LICENSE` (MIT). `SKILL.md` refers only to files inside its own folder.
- Tests live in `tests/<name>/`, outside the skill, because the whole skill folder is copied to users' computers. Evals live in the skill's `evals/`, where the evaluator expects them; keep them small and never link them from `SKILL.md`.
- Tools for maintainers are dependencies of this repository (`pyproject.toml`, `uv.lock`), never of a skill.

## Skill format

- `SKILL.md`: fewer than 500 lines and 5,000 tokens. Description up to 1,024 characters. Only the six fields of the Agent Skills format.
- References are one level deep and named in `SKILL.md`. A page over 100 lines starts with a list of contents.
- One command in each code block. No chained commands.
- Plain English for people who have never heard of the subject. Explain a technical word at its first use.
- Raise `metadata.version` with every change a user would notice.

## Checks

Run all of these before a commit, with `-B` so that no `__pycache__` lands in a skill:

- `uv run python -B tests/<name>/run.py`
- `uv run ruff check .`
- `uv run skillevaluator tier3 validate skills/<name> --strict`
- after changing a script or a test: `uv run python -B tests/<name>/selftest.py`, which plants faults and expects the tests to notice

Say what was tested in honest words. A simulated device is not a real one.

## Never

- Private data: serial numbers, IMEIs, names, e-mail addresses, home folder paths, employers. Tests use made-up values.
- A dependency, a workflow file or a push that the owner didn't ask for.
- An eval assertion that names the skill's own files. Describe the result; the comparison run without the skill has to be able to reach it.
