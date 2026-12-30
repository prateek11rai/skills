# Testing: a test bed for the device

Read this when a system runs on the device and before telling the person what works. It also applies to a ready-made ROM: the same checks say what that build can and can't do on this unit.

- [What a claim may say](#what-a-claim-may-say)
- [The status page](#the-status-page)
- [Checks on the device](#checks-on-the-device)
- [Tests that need no device](#tests-that-need-no-device)
- [Testing the tests](#testing-the-tests)
- [What needs a person](#what-needs-a-person)
- [When to run what](#when-to-run-what)

## What a claim may say

Four words, and they are different claims:

| Word | Means |
|---|---|
| **Builds** | It compiled or was assembled. Nothing ran |
| **Matches the original** | Its values or steps were compared with the original system's and are equal |
| **Runs** | It started on the device and did something, in a test or simulation |
| **Works** | The real thing was done on the real device, the way a person would: a page loaded over Wi-Fi, a finger swiped, the device slept unplugged and woke |

Say which one, and where it was tested. A simulated test is not a real one, and a test on one build is not a test of another.

## The status page

`status.md` in the device folder has one row for each part of the device, in the person's words:

| Part | State | How it was checked |
|---|---|---|
| Screen | Works | Seen: colours right, upright. 60 pictures a second counted |
| Wi-Fi | Works | Joined a network, loaded a page, still connected after sleep |
| Mobile data | Built, not tested | No active SIM |
| Sleep | Works, uses too much | Slept 2 min 40 s unplugged and woke. About 60 % of the battery in 19 hours; cause not found |

Update it in the same step as the change. Faults that are known and open belong there too, with what was ruled out. LineageOS's list of what a device must support is a good list of rows.

## Checks on the device

The starter files of a port (`references/port/starting-the-repositories.md`) bring a first test bed with ten checks that only say "it answers". For a ready-made ROM, run `assets/repository/device/tests/device/check.py` as it is. Grow it part by part.

One command runs them all; a word after it runs only the checks with that word in their name. The format that worked:

- **Each check is one small function** that returns what it measured, as a short text, or raises an error. "Decoded 120 pictures in 2.1 s, all equal to the software decoder's" is a result; "OK" is not.
- **Three outcomes:** PASS with the measurement, FAIL with what was expected and what came, SKIP with what was missing ("no memory card").
- **Every check has a time limit**, so a hanging driver shows up as a failure instead of stopping the run.
- **Checks that share hardware run one after the other**, the rest at the same time. Put each into a lane: camera, sound, radio, storage.
- **Two groups:** checks that belong to the chip, which should pass on any device with it, and checks that belong to this device. Someone with a sibling device starts with the chip group.
- **A report file** as a table and as data, for the status page or an issue. It holds no network names, numbers or addresses.
- **It does nothing the person didn't agree to:** no calls, no SMS, no mobile data, back camera only, and it deletes what it recorded.
- **It tests whatever system runs on the device**, so a downloaded build can be checked without building anything.

Small test programs for the device (decode a clip, play and record a tone, open a library the way Android does) are compiled once and kept with the checks.

Checks that paid for themselves:

| Check | What it caught |
|---|---|
| Overwrite, extend, rename and delete a file on the shared storage | Apps couldn't save: only creating worked |
| A short sleep started on purpose, then a look for an unwanted restart | Restart instead of sleep |
| Charge voltage, currents and battery tables against the original | Overcharging |
| Partition table in the kernel log against the original | Raw access 8 MB off |
| Pictures a second, counted from the panel's interrupts | Stutter from a nonsense refresh rate |
| End the system bar on purpose | A frozen picture until restart |
| No crash and no kernel error during the whole run | Several of the above, earlier |

## Tests that need no device

Much can be caught before the cable is touched, and by anyone without the hardware:

- **The finished images:** every file, library, service, link and app that should be there is there; every library finds the libraries it needs; nothing private is inside. Compare with the last release and list what changed. If two builds changed in the same places, one run on the device covers both.
- **The drivers:** the comparison with the original kernel's steps (`references/port/porting.md`), in a container.
- **The installer, on a made-up device.** The scripts that write to storage are the most dangerous code in the project. Let a stand-in answer in place of `adb`, with a file playing the storage, and really run what the scripts send. Test the layout, where every part lands, backup and restore, and an installation cut short at several points and started again. This found three real faults the first time it ran: a cut-short first installation couldn't be restarted, a second run kept the old, smaller app area, and the backup failed on the oldest Python the readme promised.
- **The sources:** scripts parse, links and paths named in the texts exist.
- **Privacy:** see `references/finish/sharing.md`.

Use the language's own test library; a tool like this should need nothing installed.

## Testing the tests

A test that can't fail is decoration. Break the code on purpose, one place at a time, in a copy: an offset changed, a check turned into `if False`, a size off by one. Every planted fault has to be noticed by some test. Twenty-one faults were planted in the installer; the first run found twenty, and the missed one showed which test was too weak.

## What needs a person

A pass is not everything. End each run with the list of what only a person can confirm, as exact requests:

- a finger on the screen: corners and a swipe;
- headphones in, a radio station;
- a position outdoors;
- one Bluetooth pairing;
- a memory card, a USB stick;
- a look at the screen for colours and direction.

Ask for these together, once, not one per day.

## When to run what

| When | Run |
|---|---|
| After a small change | Only the checks that belong to it |
| After a new kernel | Everything on the device |
| After changing security rules | Start every build variant, then everything |
| Before telling the person "done", and before sharing a build | Everything, after a cold start; sleep without the cable; the list for the person |
| After changing a test | The planted faults |
