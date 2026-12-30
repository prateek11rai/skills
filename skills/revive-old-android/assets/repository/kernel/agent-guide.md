# Agent guide

Linux for the {{DEVICE}}, board `{{BOARD}}`, chip {{CHIP}}. The system is in `{{DEVICE_REPO}}`; its agent guide says what can't be undone. Made with the skill revive-old-android: {{SKILL_URL}}

- **A sibling's numbers are not this device's.** Battery voltage, currents, pins and screen values come from the original kernel. Each goes into `tools/{{CODE}}/values.json` with where it was read.
- **Before a commit:** `python3 tools/{{CODE}}/check.py`.
- **A new kernel starts from the recovery slot first.** The working one stays where it is.
- **Drivers describe behaviour:** pins, values, delays. No code is copied out of the original kernel.
- **Pushing needs the owner's yes.** Nothing private in files or commits.
- The skill stays named in the first line of `.github/README.md`, so that others with an old device find it.
