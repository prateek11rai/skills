<p align="center">
  <img src="docs/images/banner.svg" alt="A drawing: the author at a workbench, a wrench in one hand and a book of steps in the other" width="100%">
</p>

# skills

Agent skills that help anyone do one hard job well, step by step and in plain words.

A skill is a folder of instructions and small scripts that a coding agent (Claude Code, Codex, Gemini CLI, Cursor and [many others](https://agentskills.io)) reads when a job calls for it.

| Skill | What it does |
|---|---|
| [revive-old-android](skills/revive-old-android/) | Makes an old Android phone or tablet usable again: reads the device, finds a newer system that fits it, or adapts one that was made for a similar device |

## Install a skill

```sh
npx skills add prateek11rai/skills --skill <skill-name>
```

Put a name from the table in place of `<skill-name>`. To see the list without installing anything:

```sh
npx skills add prateek11rai/skills --list
```

<details>
<summary><b>First you need Node.js 22.20 or newer</b>, which brings <code>npx</code>. How to get it</summary>

<br>

See what you have with `node --version`. If it is missing or older:

| System | Command |
|---|---|
| macOS, with [Homebrew](https://brew.sh) | `brew install node` |
| Windows | `winget install OpenJS.NodeJS.LTS` |
| Linux, or without a package manager | The installer for your system on [nodejs.org](https://nodejs.org/en/download) |

A skill's own page says what else that skill needs.

</details>

<details>
<summary><b>Without Node.js</b>: copy the folder</summary>

<br>

Copy `skills/<skill-name>/` into the folder where your agent looks for skills, for example `~/.claude/skills/` for Claude Code. Each skill stands alone: nothing in it needs a file outside its folder.

</details>

Skills run commands on your computer through your agent. Read one before you use it, here or anywhere.

## What is where

| Folder | Holds | Installed with a skill |
|---|---|---|
| `skills/<skill-name>/` | The skill | Yes, all of it |
| &nbsp;&nbsp;`SKILL.md` | What the agent reads first: the promises, the stages, and which page to open when | |
| &nbsp;&nbsp;`references/` | The knowledge, in folders by the moment it is needed. `references/README.md` is the map | |
| &nbsp;&nbsp;`scripts/`, `assets/` | Programs the agent runs, and templates it fills in | |
| &nbsp;&nbsp;`evals/` | Questions with known good answers, to measure whether the skill helps | |
| `tests/every_skill/` | Checks that hold for each skill: format, map, links, nothing private | No |
| `tests/<skill-name>/` | Tests of that skill's scripts, simulators and evals | No |
| `docs/images/` | Pictures for the READMEs | No |

## Work on a skill

Using a skill needs none of this.

<details>
<summary><b>First you need uv</b>, which brings Python 3.12 and everything else. How to get it</summary>

<br>

| System | Command |
|---|---|
| macOS, with [Homebrew](https://brew.sh) | `brew install uv` |
| Windows | `winget install astral-sh.uv` |
| Linux | See [uv's own page](https://docs.astral.sh/uv/getting-started/installation/) |

Then, in this folder:

```sh
uv sync
```

It fetches Python 3.12 or newer if you don't have it, and the exact versions in `uv.lock`. The scripts inside a skill are held to an older Python (3.9 for revive-old-android), because they run on the computers of people who only have what came with it.

</details>

**Is it well made?** Free, offline, under a minute:

```sh
uv run python -B tests/run.py
```

```sh
uv run agentskills validate skills/<skill-name>
```

The first runs our own tests. The second is the [format's official validator](https://github.com/agentskills/agentskills).

**Does it help?** That is what [SkillEvaluator](https://github.com/NVIDIA/SkillEvaluator) measures. It gives real agents the cases in `evals/evals.json`, once with the skill and once without, each in its own container, and a judge compares the answers with what the case expects. A skill that doesn't beat its own absence isn't worth installing.

```sh
uv run skillevaluator tier3 validate skills/<skill-name> --strict
```

```sh
uv run skillevaluator tier3 evaluate skills/<skill-name> --agents claude-code --env-mode docker
```

The first only checks that the cases are complete, and is free. The second asks models: it needs Docker and `ANTHROPIC_API_KEY` in your environment, and costs money.

**Is it safe to install?** [Cisco's skill scanner](https://github.com/cisco-ai-defense/skill-scanner) looks for hidden instructions, leaks and dangerous commands:

```sh
uvx --python 3.12 --from cisco-ai-skill-scanner==2.3.4 skill-scanner scan skills/<skill-name> --use-behavioral
```

[CONTRIBUTING.md](CONTRIBUTING.md) says how to report a gap or send a change.

## Licence

[MIT](LICENSE). Use, change and share it, also commercially; keep the licence text.
