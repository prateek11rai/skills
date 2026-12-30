# Contributing

Reports from real use are the most useful thing you can send, and an agent can write them for you.

## A skill was wrong or missed something

Open an issue titled `<skill-name>: <what was wrong>`, with the skill's version (in its `SKILL.md`), what happened, and what should have happened. For revive-old-android the skill prepares this text itself and takes out serial numbers and names. Read it before you send it.

## Where a change goes

| You want to | Put it in |
|---|---|
| Add knowledge | A page in the folder of `references/` for the moment it is needed, and one line on the map, `references/README.md`. First look whether a page already answers the same question |
| Change what the agent always does | `SKILL.md`. It has to stay short, so only what every run needs |
| Do something exactly the same each time | A script in `scripts/`, with a test in `tests/<skill-name>/scripts/` |
| Show that the agent now decides better | A case in `evals/evals.json`, with its evidence in `evals/files/` |
| Add a picture to a README | `docs/images/<skill-name>/`, so that it isn't installed with the skill |
| Add a banner | `docs/images/<skill-name>/banner.png`: a painting in the same style as the others, 3 to 1, without any text, used exactly as it was made |
| Add a skill | `skills/<skill-name>/` with `SKILL.md`, `README.md`, `LICENSE` and `references/README.md`; `tests/<skill-name>/`; a row in the main README. `tests/every_skill/` tells you what is missing |

## Checks

Set up once with [uv](https://docs.astral.sh/uv/getting-started/installation/). `uv sync` fetches Python 3.12 or newer and the exact versions in `uv.lock`. All checks are free.

| Question | Command | Needs |
|---|---|---|
| Is it well made? | `uv run python -B tests/run.py` | Nothing |
| Do the tests notice faults? | `uv run python -B tests/<skill-name>/support/faults.py` | Two minutes |
| Does it follow the format? | `uv run agentskills validate skills/<skill-name>` | Nothing |
| Are the eval cases complete? | `uv run skillevaluator tier3 validate skills/<skill-name> --strict` | Nothing |
| Does it help? | `uv run python -B tests/does_it_help.py <skill-name>` | An agent, see below |
| Is it safe to install? | `uvx --python 3.12 --from cisco-ai-skill-scanner==2.3.4 skill-scanner scan skills/<skill-name> --use-behavioral` | Internet |

The scripts inside a skill run on the computers of people who have only what came with them, so they are held to an older Python: 3.9 for revive-old-android.

### Does it help?

Use what you have:

| You have | Add |
|---|---|
| [OpenCode](https://opencode.ai) | Nothing. It takes a free model; `opencode models` lists others for `--model` |
| A Claude subscription and Claude Code | `--agent claude` |
| A ChatGPT subscription and Codex | `--agent codex` |
| Another agent, or a model on your own computer | `--command "AGENT ARGS"`: it gets the question as its input and prints the answer |

- `--list` shows the cases and how many questions a run asks. `--cases 'choose-*'` takes only some.
- `--judge` lets another agent compare. A judge from another maker is fairer than an agent judging itself.
- The three known agents may only read. They answer in temporary folders.
- Free models may keep what they are sent. The cases hold made-up devices only; keep it that way.
- Free models have a limit; when we reached it, it was to be free again after an hour. All cases of revive-old-android ask 120 questions. At the limit the run stops and prints which cases are left. Start with `--cases` and the part you changed.
- One run is a hint, not proof. Say in your pull request which agent and model you used.

## Sending it

1. Fork, and make a branch named after the change. Keep to one topic.
2. Run the first four checks. They must pass. Run "Does it help?" too when you changed what the agent reads.
3. Raise the version in the skill's `SKILL.md`.
4. Say in the pull request how you tested it: on a real device (which one), simulated, or not at all. Say so too if an agent wrote it.

Written by an agent is fine here. Nobody having read it is not.

## What isn't accepted

- Ways past a screen lock, an account lock, a carrier lock, or an administrator's rule, and anything that changes an IMEI.
- Links to leaked programs, paid unlock sellers or unofficial driver packs. A public unlock tool may be named with its own page, the models it is for and the risk, never as a recommendation for all.
- Private data of any device or person, also in tests.
- For revive-old-android: scripts that need more than Python's standard library, or that use the network.
