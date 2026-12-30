<p align="center">
  <img src="docs/images/banner.jpg" alt="A drawing: the author at a workbench by a sunny window, a screwdriver in one hand and an open book in the other" width="100%">
</p>

# skills

Agent skills that help anyone do one hard job well, step by step and in plain words.

A skill is a folder of instructions and small scripts. A coding agent, such as Claude Code, Codex, Gemini CLI or [many others](https://agentskills.io), reads it when a job calls for it.

## The skills

- **[revive-old-android](skills/revive-old-android/)** makes an old Android phone or tablet usable again.

## Install

```sh
npx skills add prateek11rai/skills --skill <skill-name>
```

`npx` comes with [Node.js](https://nodejs.org/en/download), version 22.20 or newer. Without it, copy the folder `skills/<skill-name>/` to where your agent keeps its skills.

A skill runs commands on your computer through your agent. Read it before you use it, here or anywhere.

## What is where

```text
.
├── skills/
│   └── <skill-name>/      one skill; this folder is what gets installed
│       ├── SKILL.md       what the agent reads first
│       ├── references/    what it looks up on the way
│       ├── scripts/       programs it runs
│       ├── assets/        templates it fills in
│       └── evals/         questions that show whether the skill helps
├── tests/
│   ├── run.py             every test, in under a minute
│   ├── does_it_help.py    an agent with the skill against one without
│   ├── every_skill/       what must hold for each skill
│   └── <skill-name>/      what only that skill needs
└── docs/
    └── images/            pictures for the READMEs
```

## Test

You need [uv](https://docs.astral.sh/uv/getting-started/installation/), which brings everything else. All of it is free.

**Is it well made?** Needs no agent and no internet:

```sh
uv run python -B tests/run.py
```

**Does it help?** An agent answers each question twice, with the skill and without, and a judge compares:

```sh
uv run python -B tests/does_it_help.py <skill-name>
```

This uses [OpenCode](https://opencode.ai) with a free model. Add `--agent claude` or `--agent codex` to use a subscription you have, or `--command` for any other agent. No API key is needed.

More checks, and how to send a change: [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE). Use, change and share it, also commercially; keep the licence text.
