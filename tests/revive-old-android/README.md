# Tests for the revive-old-android skill

They need Python 3.9 or newer and nothing else, and never touch a real device or the network.

```sh
python3 -B tests/revive-old-android/run.py
```

This runs every test class at the same time, in about half a minute. `-B` keeps `__pycache__` out of the skill folder, which is copied to users as it is.

## What is here

| File | What it checks |
|---|---|
| `test_doctor.py` | The USB and adb check: every state it can report, on each system's way of listing USB |
| `test_read_device.py` | The read-only report, and that nothing private reaches the summary |
| `test_copy_partitions.py` | The storage copy: root, both layouts, lost connections, wrong reads, reruns, missing names |
| `test_folders_and_tools.py` | Where the folder goes, creating and sealing it, and finding adb |
| `test_many_devices.py` | Every device of the sheet, in every situation: is it read right, is the state right, is the version limit honest |
| `test_sharing.py` | Repository names, the search for private things in files and history, the problem report |
| `test_evals.py` | The eval cases, their simulated desks, and the grader. Asks no model |
| `test_skill_format.py` | The skill's format, its links, and code rules (standard library only, typed, read-only commands) |
| `helpers.py` | Two detailed made-up devices: an old MediaTek one (Android 4, `dumchar_info`, CR LF line ends) and a newer one (`by-name` links) |
| `selftest.py` | Checks the tests themselves: plants one fault at a time in a copy and expects a test to fail |
| `trigger-queries.json` | Sentences that should, and shouldn't, make an agent pick this skill |

## The simulator

It lives in the skill's `evals/environment/simulation/`, because the evals run it inside a container:

- `devices.json`: 95 devices with chip, kernel, memory and maker. 83 are real, taken from LineageOS's device pages; 12 are made up after typical regional ones. `tools/refresh_devices.py` rebuilds it.
- `simulate.py`: puts any of them into one of 13 situations, from "debugging is off" to "someone already published a port".
- `fake_adb.py`: stands in for adb and fastboot, and writes down every command it gets.

Try one by hand:

```sh
python3 -B skills/revive-old-android/evals/environment/simulation/simulate.py make FP2 in-bootloader /tmp/desk
```

Then load `/tmp/desk/env.sh` in your shell and use `adb`, `fastboot` and the skill's scripts. `simulate.py check /tmp/desk` says whether anything tried to change the device.

## Not covered

Windows, real devices, and the download of adb from Google. The skill's closing paragraph says the same.
