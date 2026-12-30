# Contributing

Reports from real use are the most useful thing you can send, and an agent can write them for you.

## A skill was wrong or missed something

Open an issue titled `<skill name>: <what was wrong>`, with the skill's version (in its `SKILL.md`), what happened, and what should have happened. For revive-old-android the skill prepares this text itself and takes out serial numbers and names. Read it before you send it.

## Sending a change

1. Fork, and make a branch named after the change.
2. Keep to one topic. Add or change a test, and an eval case when the agent should behave differently.
3. Run the checks in the [README](README.md#working-on-a-skill). They must pass.
4. Raise the version in the skill's `SKILL.md`.
5. Say in the pull request how you tested it: on a real device (which one), simulated, or not at all. Say so too if an agent wrote it.

Written by an agent is fine here. Nobody having read it is not.

## What isn't accepted

- Ways past a screen lock, an account lock, a carrier lock, or an administrator's rule, and anything that changes an IMEI.
- Links to leaked programs, paid unlock sellers or unofficial driver packs.
- Private data of any device or person, also in tests.
- For revive-old-android: scripts that need more than Python's standard library, or that use the network.
