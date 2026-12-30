# Tests for the revive-old-android skill

They need Python 3.9 or newer and nothing else, and never touch a real device or the network.

```sh
python3 -B tests/run.py revive-old-android
```

This runs every test class at the same time, in under a minute. `-B` keeps `__pycache__` out of the skill folder, which is copied to users as it is.

## What is here

| Folder | File | What it checks |
|---|---|---|
| `scripts/` | `test_doctor.py` | The USB and adb check: every state it can report, on each system's way of listing USB |
| | `test_read_device.py` | The read-only report, and that nothing private reaches the summary |
| | `test_copy_partitions.py` | The storage copy: root, both layouts, lost connections, wrong reads, reruns, missing names |
| | `test_folders_and_tools.py` | Where the folder goes, creating and sealing it, and finding adb |
| | `test_kernel_facts.py` | Reading a maker's kernel file: every way of packing, settings, hardware description |
| | `test_sharing.py` | The two repositories of a port and their starter test bed, the search for private things in files and history, the problem report |
| | `test_code_rules.py` | Standard library only, exact types, read-only commands |
| `simulated_devices/` | `test_many_devices.py` | Every device of the sheet, in every situation: is it read right, is the state right, is the version limit honest |
| | `refresh_devices.py` | No test: rebuilds the sheet from LineageOS's device pages |
| `evals/` | `test_evals.py` | The eval cases, their evidence and simulated desks, and the grader. Asks no model |
| | `trigger-queries.json` | Sentences that should, and shouldn't, make an agent pick this skill |
| `support/` | `helpers.py` | Two detailed made-up devices: an old MediaTek one (Android 4, `dumchar_info`, CR LF line ends) and a newer one (`by-name` links) |
| | `case_as_text.py` | Writes down what a simulated device answers, for `tests/does_it_help.py`: its agents only read files |
| | `faults.py` | Tests the tests: plants one fault at a time in a copy and expects a test to fail |

What holds for every skill, such as format, map and links, is in `tests/every_skill/`.

## The simulator

It lives in the skill's `evals/environment/simulation/`, because the evals run it inside a container:

- `devices.json`: 95 devices with chip, kernel, memory and maker. 83 are real, taken from LineageOS's device pages; 12 are made up after typical regional ones. `simulated_devices/refresh_devices.py` rebuilds it.
- `simulate.py`: puts any of them into one of 13 situations, from "debugging is off" to "someone already published a port".
- `fake_adb.py`: stands in for adb and fastboot, and writes down every command it gets.

Try one by hand:

```sh
python3 -B skills/revive-old-android/evals/environment/simulation/simulate.py make FP2 in-bootloader /tmp/desk
```

Then load `/tmp/desk/env.sh` in your shell and use `adb`, `fastboot` and the skill's scripts. `simulate.py check /tmp/desk` says whether anything tried to change the device.

## Not covered

Windows, real devices, and the download of adb from Google. The skill's closing paragraph says the same.
