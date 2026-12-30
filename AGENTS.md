# skills

Agent skills, one folder each in `skills/`. Everything in a skill's folder is installed on users' computers; everything outside it is not. `README.md` has the layout.

## Run

| What | Command |
|---|---|
| Set up | `uv sync` |
| All tests | `uv run python -B tests/run.py` |
| One test file | `uv run python -B tests/run.py --only test_format` |
| Do the tests notice faults | `uv run python -B tests/<skill-name>/support/faults.py` |
| Code style | `uv run ruff check .` |
| Format | `uv run agentskills validate skills/<skill-name>` |
| Evals, check only | `uv run skillevaluator tier3 validate skills/<skill-name> --strict` |
| Evals, for real | `uv run skillevaluator tier3 evaluate skills/<skill-name> --agents claude-code --env-mode docker` |

The last one costs money: ask first. Run the others before a commit; `faults.py` when a script or test changed. Keep the `-B`: it stops Python from leaving files in a skill.

## Rules

- A new reference page goes in the folder of the moment it is needed, and on the map in `references/README.md`. The rules for pages are there.
- An eval case asks for a decision and says what a good answer contains, never which of the skill's files was read: the run without the skill must be able to pass it.
- Skill scripts use only Python's standard library.
- Pictures go in `docs/images/`, never in a skill.
- No private data anywhere: serial numbers, names, e-mail addresses, home folder paths, employers.
- Raise `metadata.version` in `SKILL.md` with each change a user would notice. It stays at 0.0.x until the first release.
- Ask before a push, a new dependency or a workflow file.
