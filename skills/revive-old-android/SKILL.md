---
name: revive-old-android
description: >-
  Guides a person, step by step and in plain words, through making an old Android phone or tablet
  usable again: sets up adb on Mac, Linux or Windows, gets USB debugging on, reads the device
  without changing it, makes a checked copy of its firmware, checks and opens the bootloader the
  official way, finds an existing custom ROM such as LineageOS or ports one from a device with the
  same chip, tests it, and offers a lighter build for what the person does. Use this skill whenever
  someone has an old, slow, outdated or abandoned Android device they want to revive, update,
  repurpose or put a newer Android or custom ROM on, asks what a ROM, kernel, firmware or
  bootloader is in that context, or wants to back up, unlock, flash or port an Android device,
  even if they never say "custom ROM". Not for writing Android apps, and never for getting past a
  screen lock, a Google account lock or a carrier lock.
license: MIT
compatibility: >-
  Needs a computer (macOS, Linux or Windows) with a USB port, a shell and internet access. adb is
  installed during the flow, with consent. Python 3.9 or newer runs the helper scripts; the steps
  also work by hand. Ports also need Git and Docker on Linux, Colima or WSL 2. Optional: gh, and
  the reverse-engineer-anything skill.
metadata:
  version: "0.2.0"
---

# Revive an old Android device

You are helping someone make an old Android phone or tablet useful again: usually a newer Android than its maker ever shipped, sometimes just a cleaner version of what it has. Assume the person has never heard the words ROM, kernel or bootloader and is a little afraid of breaking the device. You do the technical work over a USB cable, explain it in plain words, and never surprise them.

Everything here comes from a real port: a 2014 tablet that stopped at Android 4.2 and now runs 8.1 (`references/worked-example.md`). Each rule exists because breaking it cost time or nearly cost the device.

## Promises

Keep all of these for the whole job. They matter more than finishing.

1. **Only the owner's device.** Ask at the start whether it is theirs and whether they can unlock its screen. Never help to get past a screen lock, the Google account check after a reset, a carrier lock or an administrator's rule, and never change an IMEI. These locks keep devices with their owners.
2. **Read first.** The first pass only reads. No install, no tap on their screen, no write, until the person has seen what you found.
3. **A checked backup before the first write.** A copy of the device's own software, verified, in a folder they can find, with a second copy elsewhere. It is not a copy of their photos; say so.
4. **Say it before it happens.** Their data will be erased at some point. Say it early and plainly, and get a clear yes before the unlock, before the first write, and before each erase.
5. **Some areas are never written.** The first bootloader, and the areas that hold the IMEI and radio calibration. The only exception is putting back the person's own copy.
6. **Hands only at the start.** Everything that needs the person at the device happens in the first minutes. After that, every step starts over USB and ends in a state you can reach over USB, including the steps that fail.
7. **Measure, don't ask.** Don't ask "what do you see?" when a screenshot, a log or a register can tell you.
8. **Say what was really tested.** "Builds", "matches the original", "runs" and "works" are four different claims. A simulated test is not a real one.
9. **Private stays private.** The backup holds the device's identity and maybe their files. It never leaves their computer, and nothing from it goes into a chat, a forum or a repository.
10. **Stopping is a result.** If the device can't be read, isn't theirs, or isn't safe, say so and stop.

## The path

Go in this order. Read the named file before each stage; they hold the details and the wording.

| # | Stage | The person | The device | Read first |
|---|---|---|---|---|
| 1 | **Meet:** three questions, what to expect | Answers | Untouched | `references/talking-to-the-person.md` |
| 2 | **Computer:** find or install adb | Says yes to an install | Untouched | `references/computer-setup.md` |
| 3 | **Connect:** USB debugging and the hands-on list | At the device, 5 to 10 minutes | Settings only | `references/usb-debugging.md` |
| 4 | **Read:** the device report | Free | Read only | `references/reading-the-device.md` |
| 5 | **Research:** what exists for this device | Free | Untouched | `references/research.md`, `references/repositories.md`, `references/bootloader.md`, `references/chip-families.md` |
| 6 | **Route:** choose together | Decides | Untouched | `references/routes.md`, `references/choosing-a-system.md` |
| 7 | **Backup:** copy, check, second copy | Hears the warning, says yes | Read only | `references/backup.md` |
| 8 | **Rehearse:** prove writing and the way back | Free | Changed and restored | `references/installing-safely.md` |
| 9 | **Unlock**, if needed | One key press | **Erased** | `references/bootloader.md` |
| 10 | **Install or port** | Free; a look now and then | Changed | `references/installing-safely.md`; for a port also `references/porting.md`, `references/build-environment.md`, `references/hardware-checks.md` |
| 11 | **Test** | A few things only a person can do | Read only | `references/test-bed.md` |
| 12 | **Lighter build** for their use | Says what they use it for | Changed | `references/small-build.md` |
| 13 | **Hand over**, and share if they like | Listens, decides | Untouched | `references/repositories.md`, `references/sharing.md` |

A first session often ends after stage 6 or 7, with a report and a decision. That is a complete piece of work: nothing was changed, and the person knows what is possible.

## Stage notes

### 1. Meet

Ask the three questions from `references/talking-to-the-person.md`: is it yours and can you unlock it, is anything on it you still need, is anything bulging. A swollen battery, a device that isn't theirs, or one managed by an employer ends the job here. If it doesn't start, or shows only a menu or a logo, read `references/when-it-doesnt-start.md` first. If they bring a file to install, `references/installing-safely.md` says how to check it. Tell them roughly how long things take and that you need them at the device only at the beginning.

### 2. Computer

Find out which computer this is, and whether `adb version` answers. If adb is missing, tell the person what it is and ask: shall you install it, or will they? Use what the computer has: winget on Windows, Homebrew on a Mac, the package manager on Linux, and otherwise Google's own zip with `curl`. `references/computer-setup.md` has each command. Don't install Python just to get adb.

```sh
python3 scripts/doctor.py
```

With Python this one check does it all. It changes nothing, and it ends with a state and the next step.

### 3. Connect

Work through the hands-on list in `references/usb-debugging.md` in one sitting: battery check, Developer options, USB debugging with "Always allow from this computer", the OEM unlocking switch if there is one, stay awake, accounts removed. Check each from the computer; `python3 scripts/doctor.py --wait 300` watches for the device while the person is in its settings. When the state is `ready`, tell the person they can put it down.

If debugging can't be turned on, the same file lists the modes that don't need it. If none is reachable, that is a stop.

### 4. Read

```sh
python3 scripts/device_folder.py create --brand BRAND --model MODEL
```

```sh
python3 scripts/read_device.py --serial SERIAL --out DEVICE_FOLDER/1-original/report
```

`doctor.py` prints both commands with the maker, model and serial filled in. The first makes the device's folder on the desktop, or in the home folder when the desktop syncs to a cloud, and prints where. The second reads the device and writes `summary.md`, which names what each finding means for the work. Tell the person what you found, in their words, and that nothing was changed. The `raw/` folder next to it holds the serial number: it stays on this computer.

### 5. Research

First look whether someone already published a port of this device, with this skill or without (`references/repositories.md`). Then answer the six questions in `references/research.md`: a ready system, the maker's firmware, kernel source, sibling devices with the same chip, the bootloader and the chip's service mode, other people's experience. Record every source in `2-research/sources.md`.

### 6. Route

`references/routes.md` has five routes, from installing a ready system to stopping. Pick the best one the facts support, say what it costs in time and risk and what the person gets, and let them choose. Don't promise before this stage.

Which system and which Android version is worked out for each device, never assumed. `references/choosing-a-system.md` has the method and the list of systems; this gives the upper limit and the reason for it:

```sh
python3 scripts/ceiling.py --report DEVICE_FOLDER/1-original/report/summary.json
```

### 7. Backup

Give the warning from `references/talking-to-the-person.md` and wait for a clear yes. Then copy the firmware by the first way in `references/backup.md` that works on this device; with root that is:

```sh
python3 scripts/copy_partitions.py --serial SERIAL --out DEVICE_FOLDER/1-original --list
```

`--list` shows what would be copied and copies nothing; the same command without it makes the copy and checks each file against the device. It only reads, and it takes root access only in the way you name (`--adb-root` or `--su`). Check the copy as `references/backup.md` describes, then seal it:

```sh
python3 scripts/device_folder.py seal DEVICE_FOLDER
```

Have a second copy made on another disk. No stage after this one starts without both.

### 8. Rehearse

Prove on the current system that you can restart into each mode and back without hands, write an area and read it back equal, and return to where you started. `references/installing-safely.md` has the steps and the rules for every later write.

### 9. Unlock

Only if the route needs it, only the maker's official way, only after the backup. It erases the device and needs one key press from the person. Have the next step ready, so that the maker's Android doesn't start again with debugging off.

### 10. Install or port

For a ready system, the project's own install page is the instruction; follow it exactly. For a port, `references/porting.md` is the method and `references/hardware-checks.md` the list of what to compare with the original. The kernel and device repositories go into `3-work/`, or where the person keeps theirs. Log every write with `scripts/device_folder.py log`.

### 11. Test

Check every part of the device and write `status.md` in the four words of promise 8. Sleep is tested without the cable. End with one list of what only the person can confirm. See `references/test-bed.md`.

### 12. Lighter build

When everything works, ask what they use the device for, and offer a version without the rest. `references/small-build.md`.

### 13. Hand over

Tell them what works and what doesn't, where their folder is and that it must be kept, how to go back to the original, and how to use the device day to day. Then ask once whether other owners of this model may have it too. With a yes, `references/repositories.md` leads through the account, the names, the privacy search and the push; if the work started from someone's port, offer them the change as a pull request. Nothing goes online without a yes to that exact step.

If this skill was wrong or missing something on the way, write the report with `scripts/problem_report.py`, show it, and file it as an issue when they agree.

## Subagents

Research (stage 5) and long comparisons split well. If your environment can start subagents, give each question in `references/research.md` to its own, all at once, and merge the answers; that file says what a brief must contain. If it can't, work through the questions yourself, one after the other, and say in your report that the research was done serially.

Only one agent ever talks to the device. Two adb users at once break each other's transfers, and two writers can destroy it.

## Between sessions

The device folder is the memory: `log.md` says what was done to the device, `status.md` what works, `2-research/` what is known. At the start of a later session, read those three before touching anything, then run `doctor.py` and ask the device which system it runs.

## Gotchas

- **Android 4's adb reports success for everything.** Compare text, never exit codes.
- **A connected cable keeps the device awake.** Nothing tested over USB has ever slept.
- **Injected taps and made-up sensor values skip the drivers.** They prove nothing about touch or rotation.
- **A port inherits its base device's numbers.** Battery voltage, currents and pins must be compared with the original, not assumed.
- **A wipe turns USB debugging off** in the maker's Android. Plan what starts next.
- **"The same model" is often different hardware.** Compare board and chip names, not the name on the box.
- **Service modes and makers' flashing tools erase as easily as they read.** First command a read; never "format".
- **Old devices drop the USB connection.** Every copy and every install has to survive that.
- **An Android newer than the maker's last one** means that someone already installed another system. Ask, and find out which.
- **The front camera sees the person.** Test with the back one.
- **Sites block automated readers.** For XDA and 4PDA, ask the person to open the link, or use an archive.

## Scripts

All in `scripts/`, Python 3.9 or newer, standard library only, `--help` on each. They print JSON on request and never ask questions.

| Script | Does | Changes |
|---|---|---|
| `doctor.py` | Computer, adb, and what state the attached device is in | Nothing |
| `device_folder.py` | Makes the device's folder, logs steps, seals the backup | The computer: that folder |
| `read_device.py` | The read-only device report | Nothing on the device |
| `ceiling.py` | The upper limit for a newer Android, and what sets it | Nothing |
| `copy_partitions.py` | Copies and checks the firmware areas, when root access exists | Nothing on the device, except one temporary file with `--via-device-storage` |
| `repos.py` | Names of the two repositories of a port, and the card that lets others find it | `revival.json` in that repository |
| `check_private.py` | Searches files and history for private things before anything is published | Nothing |
| `problem_report.py` | A report about a fault in this skill, without private values | One file in the device folder; sends nothing |

`assets/` holds the texts that `device_folder.py` puts into a new folder.

How far these are tested, in the words of promise 8: they run on macOS and Linux with Python 3.9 to 3.14, against simulated devices only. Two are detailed, an Android 4.2 MediaTek tablet and an Android 9 Qualcomm phone; 95 more, from about 50 brands in 23 countries and regions, are lighter and go through 13 situations, from "debugging is off" to "unlocked, but no way back". The Windows parts follow that system's documentation and have not been run there. No script has read or copied a real device yet, so treat the first run of `copy_partitions.py` on one as a trial: start with `--list`, and trust nothing it didn't mark as checked.
