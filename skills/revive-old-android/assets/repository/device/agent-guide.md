# Agent guide

{{SYSTEM}} (Android {{ANDROID}}) for the {{DEVICE}}, board `{{BOARD}}`, chip {{CHIP}}. Made with the skill revive-old-android; it holds the method: {{SKILL_URL}}

## What can't be undone

- **Backup first.** Write nothing to the device before a checked copy of its own software exists. Never write the first bootloader or the areas with the device's identity. TODO: their names on this device.
- **Ask before erasing** anything on a device, and before a restart while somebody uses it.
- **Pushing, tags and releases need the owner's yes,** each time.
- **Nothing private in here:** no backups, serial numbers, IMEI, hardware addresses, network names; no real names, e-mail addresses or home folders; no pictures of people.
- **No calls, SMS or mobile data** in tests. Back camera only.

## Checks

| When | Run |
|---|---|
| Before every commit | `python3 tests/run.py` |
| After a change to the system or the kernel | `python3 tests/run.py device`, or only the checks with a word: `python3 tests/run.py device wifi` |
| Before a release | Both, after a cold start, and the list for people in `docs/status.md` |

## Rules

- A part "works" when the real thing was done on the real device. `docs/status.md` changes in the same commit as the part.
- A fault that was fixed gets a check in `tests/`, so that it can't come back unseen.
- `kernel/COMMIT` names only a commit that was pushed.
- The skill stays named in the first line of the README, so that others with an old device find it.
