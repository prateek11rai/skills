# skills

Agent Skills by [prateek11rai](https://github.com/prateek11rai): folders of instructions and small scripts that teach a coding agent (Claude Code, Codex, Gemini CLI, Cursor and others) to do one job well.

| Skill | What it does |
|---|---|
| [revive-old-android](skills/revive-old-android/) | Guides anyone, step by step and in plain words, through making an old Android phone or tablet usable again |

## Install one

```sh
npx skills add prateek11rai/skills --skill revive-old-android
```

Or copy the skill's folder into your agent's skills folder. Each skill stands alone: nothing in it points outside its folder.

## What is where

| Folder | Holds |
|---|---|
| `skills/<name>/` | One skill: `SKILL.md`, its own `README.md` and `LICENSE`, `references/`, `scripts/`, `assets/`, `evals/` |
| `tests/<name>/` | Tests of that skill's scripts, texts and simulator. Kept outside, so they aren't installed with it |
| `tools/` | Small programs for keeping a skill up to date |

## Working on a skill

To use a skill you need none of this. To change one you need [uv](https://docs.astral.sh/uv/), and for live evals Docker (on a Mac, Colima does) and a model provider's API key. uv installs the rest from `pyproject.toml` and `uv.lock`:

| Tool | Why |
|---|---|
| [SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator) | Runs the evals: real agents, with and without the skill, in containers |
| Ruff | Checks the Python code |
| PyYAML | Reads LineageOS's device pages in `tools/refresh_devices.py` |

```sh
uv sync
```

```sh
uv run python -B tests/revive-old-android/run.py
```

```sh
uv run skillevaluator tier3 validate skills/revive-old-android --strict
```

```sh
uv run skillevaluator tier3 evaluate skills/revive-old-android --agents claude-code --env-mode docker
```

The last one asks models and costs money; it reads `ANTHROPIC_API_KEY` from your environment. The others are free and offline.

See [CONTRIBUTING.md](CONTRIBUTING.md) for reporting a gap or sending a change.

## Licence

[MIT](LICENSE). Use, change and share it, also commercially; keep the licence text.
