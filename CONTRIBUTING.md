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
| Add a skill | `skills/<skill-name>/` with `SKILL.md`, `README.md`, `LICENSE` and `references/README.md`; `tests/<skill-name>/`; a row in the main README. `tests/every_skill/` tells you what is missing |

## Sending it

1. Fork, and make a branch named after the change. Keep to one topic.
2. Run the checks in the [README](README.md#work-on-a-skill). They must pass.
3. Raise the version in the skill's `SKILL.md`.
4. Say in the pull request how you tested it: on a real device (which one), simulated, or not at all. Say so too if an agent wrote it.

Written by an agent is fine here. Nobody having read it is not.

## What isn't accepted

- Ways past a screen lock, an account lock, a carrier lock, or an administrator's rule, and anything that changes an IMEI.
- Links to leaked programs, paid unlock sellers or unofficial driver packs.
- Private data of any device or person, also in tests.
- For revive-old-android: scripts that need more than Python's standard library, or that use the network.
