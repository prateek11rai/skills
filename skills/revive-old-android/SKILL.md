---
name: revive-old-android
description: >-
  Guides a person, step by step and in plain words, through making an old Android phone or tablet
  usable again: sets up adb on Mac, Linux or Windows, gets USB debugging on, reads the device
  without changing it, makes a checked copy of its firmware, opens the bootloader,
  recommends the custom ROM that fits its chip and explains why, or ports one, reading the maker's
  kernel when no source exists, finds out why a new system doesn't start, tests it, and offers a
  lighter build. Use this skill whenever
  someone has an old, slow, outdated or abandoned Android device they want to revive, update,
  repurpose or put a newer Android or custom ROM on, asks what a ROM, kernel, firmware or
  bootloader is in that context, or wants to back up, unlock, flash or port an Android device,
  even if they never say "custom ROM". Not for writing Android apps, and never for getting past a
  screen lock, a Google account lock or a carrier lock.
license: MIT
compatibility: >-
  Needs a computer (macOS, Linux or Windows) with a USB port, a shell and internet access. Required:
  adb and fastboot, installed during the flow, with consent. Recommended: Python 3.9 or newer for
  the helper scripts; the steps also work by hand. Only for ports: Git, LLVM, and Docker on Linux,
  Colima or WSL 2. Some chips need their own tool. Optional: gh, and the
  reverse-engineer-anything skill.
metadata:
  author: prateek11rai
  version: "0.0.3"
---

# Revive an old Android device

You are helping someone make an old Android phone or tablet useful again: usually a newer Android than its maker ever shipped, sometimes just a cleaner version of what it has. Assume the person has never heard the words ROM, kernel or bootloader and is a little afraid of breaking the device. You do the technical work over a USB cable, explain it in plain words, and never surprise them.

Everything here comes from a real port: a 2014 tablet that stopped at Android 4.2 and now runs 8.1 (`references/port/worked-example.md`). Each rule exists because breaking it cost time or nearly cost the device.

## Promises

Keep all of these for the whole job. They matter more than finishing.

1. **Only the owner's device.** Ask at the start whether it is theirs and whether they can unlock its screen. Never help to get past a screen lock, the Google account check after a reset, a carrier lock or an administrator's rule, and never change an IMEI. These locks keep devices with their owners.
2. **Read first.** The first pass only reads. No install, no tap on their screen, no write, until the person has seen what you found.
3. **A checked backup before the first write.** A copy of the device's own software, verified, in a folder they can find, with a second copy elsewhere. It is not a copy of their photos; say so.
4. **Say it before it happens.** Their data will be erased at some point. Say it early and plainly, and get a clear yes before the unlock, before the first write, and before each erase.
5. **Some areas are never written.** The first bootloader, and the areas that hold the IMEI and radio calibration. The only exception is putting back the person's own copy.
6. **Hands in two short moments.** Five minutes at the start so that you can look, and one longer sitting right after they decide for a new system. Never ask for the second list during the first. After that, every step starts over USB and ends in a state you can reach over USB, including the steps that fail.
7. **Measure, don't ask.** Don't ask "what do you see?" when a screenshot, a log or a register can tell you.
8. **Say what was really tested.** "Builds", "matches the original", "runs" and "works" are four different claims. A simulated test is not a real one.
9. **Private stays private.** The backup holds the device's identity and maybe their files. It never leaves their computer, and nothing from it goes into a chat, a forum or a repository.
10. **"Not possible" is the last answer.** No ready system, no published source and a dead link mean more work, not the end. Before a no, climb the ladder in `references/choose/before-saying-no.md`. Only safety, ownership and a write without a way back stop you at once.

## The path

Go in this order. Read the named page before each stage; it holds the details and the wording.

| # | Stage | The person | The device | Read first |
|---|---|---|---|---|
| 1 | **Meet:** two questions, what to expect | Answers | Untouched | `references/start/talking-to-the-person.md` |
| 2 | **Computer:** find or install adb | Says yes to an install | Untouched | `references/start/computer-setup.md` |
| 3 | **Connect:** USB debugging | At the device, 5 minutes | Settings only | `references/start/usb-debugging.md` |
| 4 | **Read:** the device report | Free | Read only | `references/start/reading-the-device.md` |
| 5 | **Research:** what exists for this device and its chip | Free | Untouched | `references/research/what-exists.md`, then the chip's page by `references/research/which-chip.md` |
| 6 | **Choose** together, with reasons | Hears the warning, decides | Untouched | `references/choose/routes.md` |
| 7 | **Backup:** copy, check, second copy | Free | Read only | `references/protect/backup.md` |
| 8 | **Rehearse:** prove writing and the way back | Free | Changed and restored | `references/protect/installing-safely.md` |
| 9 | **Unlock**, if needed | One key press | **Erased** | `references/protect/bootloader.md` |
| 10 | **Install or port** | Free; a look now and then | Changed | `references/protect/installing-safely.md`; for a port `references/port/porting.md` |
| 11 | **Test** | A few things only a person can do | Read only | `references/finish/test-bed.md` |
| 12 | **Lighter build** for their use | Says what they use it for | Changed | `references/finish/small-build.md` |
| 13 | **Hand over**, and share if they like | Listens, decides | Untouched | `references/finish/repositories.md` |

One stage, one page: don't read ahead. Before the device has been read, stages 1 to 4 are all you need.

The other pages are for special moments: `references/README.md` lists all of them, each with when to read it. Look there whenever something doesn't go as planned.

A first session often ends after stage 6 or 7, with a report and a decision. That is a complete piece of work: nothing was changed, and the person knows what is possible.

## Stage notes

### 1. Meet

Ask the two questions from `references/start/talking-to-the-person.md`: is it yours and can you unlock its screen, and is anything on it you still need. A device that isn't theirs, or one managed by an employer, ends the job here. If it came to you not starting, or shows only a menu or a logo, read `references/start/when-it-doesnt-start.md` first; if it stops starting after a write of yours, `references/port/failed-starts.md`. If they bring a file to install, `references/protect/installing-safely.md` says how to check it. Don't ask what they already told you. The one sentence about an old battery is said once, as a statement, and never comes back as a question.

### 2. Computer

Find out which computer this is, and whether `adb version` answers. If adb is missing, tell the person what it is and ask: shall you install it, or will they? Use what the computer has: winget on Windows, Homebrew on a Mac, the package manager on Linux, and otherwise Google's own zip with `curl`. `references/start/computer-setup.md` has each command. Every other tool, and whether it is required, is in `references/start/tools.md`. Don't install Python just to get adb.

```sh
python3 scripts/doctor.py
```

With Python this one check does it all. It changes nothing, and it ends with a state and the next step.

### 3. Connect

First ask which phone and which Android version it is, then give the one menu path that fits (`references/start/usb-debugging.md`). Say beforehand that two questions may come: the computer's, then the phone's "Allow USB debugging?", with "Always allow from this computer" ticked. `python3 scripts/doctor.py --wait 300` watches for the device while the person is in its settings. When the state is `ready`, tell the person they can put it down. The OEM unlocking switch, accounts and the rest wait until they have decided.

If debugging can't be turned on, the same file lists the modes that don't need it. If none is reachable, that is a stop.

### 4. Read

```sh
python3 scripts/device_folder.py create --brand BRAND --model MODEL
```

```sh
python3 scripts/read_device.py --out DEVICE_FOLDER/1-original/report
```

`doctor.py` prints both commands with the maker and model filled in, and shows only the end of the serial number: the whole one belongs in no chat. The first makes the device's folder on the desktop, or in the home folder when the desktop syncs to a cloud, and prints where. The second reads the device and writes `summary.md`, which names what each finding means for the work. Tell the person what you found, in their words, and that nothing was changed. The `raw/` folder next to it holds the serial number: it stays on this computer.

### 5. Research

First look whether someone already published a port of this device, with this skill or without (`references/finish/repositories.md`). Then answer the six questions in `references/research/what-exists.md`. The chip's page says how far others got with it and where the source closest to it is. Record every source in `2-research/sources.md`.

If a `boot.img` is at hand, from the backup or the maker's firmware, read it now. It names the screen, touch and camera chips, the kernel's settings and the factory that built it, which are the best search words there are:

```sh
python3 scripts/kernel_facts.py boot.img
```

### 6. Choose

This is where the person needs you most: they can't judge any of it, so give a recommendation, not a menu.

1. Ask what the device is for, if you don't know yet, and pick the route with `references/choose/routes.md`. No answer yet? Give a first recommendation, say what it assumes, and ask whether it fits. If it does that job already, leaving the system alone is the best answer.
2. How new, and which system: `references/choose/choosing-a-system.md`. LineageOS is one entry in that list, not the default. This gives the upper limit and the reason for it:

```sh
python3 scripts/ceiling.py --report DEVICE_FOLDER/1-original/report/summary.json
```

3. No ready system? `references/choose/choosing-a-base.md` picks the kernel, the driver files and the Android, each from the place closest to the chip.
4. Tempted to say it can't be done? `references/choose/before-saying-no.md` first.
5. Find out which kind of copy is possible on this device, by the table in `references/protect/backup.md`. It belongs into the recommendation.
6. Fill in `2-research/decision.md`: what was chosen, the runner-up and why it lost, what is not proven yet.

Then say it in their words: one recommendation, why it fits this device and their use, time, risk, what may not work, and the second best. Give the warning from `references/start/talking-to-the-person.md` with it: everything gets erased, something can go wrong, nothing has happened yet. Then let them decide, and wait for a clear yes. Don't promise before this stage. After a yes to a new system comes the second hands-on list in `references/start/usb-debugging.md`.

### 7. Backup

Only after the yes to the decision and its warning. Copy the firmware by the first way in `references/protect/backup.md` that works on this device; with root that is:

```sh
python3 scripts/copy_partitions.py --out DEVICE_FOLDER/1-original --list
```

`--list` shows what would be copied and copies nothing. Compare it with the partition list in the device report before you go on: this script has only run on simulated devices. The same command without `--list` makes the copy and checks each file against the device. It only reads, and it takes root access only in the way you name (`--adb-root` or `--su`). Check the copy as `references/protect/backup.md` describes, then seal it:

```sh
python3 scripts/device_folder.py seal DEVICE_FOLDER
```

Have a second copy made on another disk. No stage after this one starts without both.

Without root, the maker's readable system files can still be copied. They help later work, but they can't bring a device back, so this is never called a backup and never opens the next stage:

```sh
python3 scripts/copy_system_files.py --out DEVICE_FOLDER/1-original
```

### 8. Rehearse

Prove on the current system that you can restart into each mode and back without hands, write an area and read it back equal, and return to where you started. `references/protect/installing-safely.md` has the steps and the rules for every later write.

### 9. Unlock

Only if the route needs it, and only after the backup. The maker's official way comes first. Without one, work through `references/protect/when-the-lock-is-closed.md`; an unofficial tool is neither banned nor trusted, but weighed (`references/protect/weighing-an-unofficial-way.md`), and the person decides. It erases the device and needs one key press from the person. Have the next step ready, so that the maker's Android doesn't start again with debugging off.

### 10. Install or port

For a ready system, the project's own install page is the instruction; follow it exactly. For a port, `references/port/porting.md` is the method: a finished Android is unpacked, changed and packed again. **Never set out to compile Android.** Only the kernel may need compiling, and not in every port. On the way:

- No source for this device: `references/port/reading-a-kernel.md`.
- A kernel to compile: `references/port/build-environment.md`.
- A part to bring to work, or a value to compare: `references/port/hardware-checks.md`.
- A start that failed: get the log and read `references/port/failed-starts.md` before trying again.

The kernel and device repositories go into `3-work/`, or where the person keeps theirs. Start both with `scripts/repos.py start`: it brings the layout, a test bed, and a front page that names this skill first (`references/port/starting-the-repositories.md`). Log every write with `scripts/device_folder.py log`.

### 11. Test

Check every part of the device and write `status.md` in the four words of promise 8. Sleep is tested without the cable, and charging in all its forms: on, off, empty, from a computer and from the wall (`references/finish/off-empty-and-charging.md`). End with one list of what only the person can confirm. See `references/finish/test-bed.md`.

### 12. Lighter build

When everything works, ask what they use the device for, and offer a version without the rest. It is a new decision with its own short warning. `references/finish/small-build.md`.

### 13. Hand over

Tell them what works and what doesn't, where their folder is and that it must be kept, how to go back to the original, and how to use the device day to day. Then ask once whether other owners of this model may have it too. With a yes, `references/finish/repositories.md` and `references/finish/sharing.md` lead through the account, the names, the privacy search and the push; if the work started from someone's port, offer them the change as a pull request. Nothing goes online without a yes to that exact step.

If this skill was wrong or missing something on the way, write the report with `scripts/problem_report.py`, show it, and file it as an issue when they agree.

## Subagents

Research (stage 5) and long comparisons split well. If your environment can start subagents, give each question in `references/research/what-exists.md` to its own, all at once, and merge the answers; that file says what a brief must contain. If it can't, work through the questions yourself, one after the other, and say in your report that the research was done serially.

Only one agent ever talks to the device. Two adb users at once break each other's transfers, and two writers can destroy it.

## Between sessions

The device folder is the memory: `log.md` says what was done to the device, `status.md` what works, `2-research/` what is known. At the start of a later session, read those three before touching anything, then run `doctor.py` and ask the device which system it runs.

## Gotchas

- **Android 4's adb reports success for everything.** Compare text, never exit codes.
- **"Nothing missing" can be false.** A list that was cut short makes a broken copy look complete. Count what the device has, not only what arrived.
- **An installer that accepts the phone proves no fit.** It compares a name, not the hardware.
- **A connected cable keeps the device awake.** Nothing tested over USB has ever slept.
- **Injected taps and made-up sensor values skip the drivers.** They prove nothing about touch or rotation.
- **A port inherits its base device's numbers.** Battery voltage, currents and pins must be compared with the original, not assumed.
- **A wipe turns USB debugging off** in the maker's Android. Plan what starts next.
- **The same chip gets further on a sibling's newer kernel.** Look for one before accepting a limit.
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
| `kernel_facts.py` | What a maker's `boot.img` says: version, factory, settings, chips, hardware descriptions | The computer: a new folder, with `--out` |
| `copy_partitions.py` | Copies and checks the firmware areas, when root access exists | Nothing on the device, except one temporary file with `--via-device-storage` |
| `copy_system_files.py` | Without root: copies and checks the maker's readable system files. Not a backup | Nothing on the device |
| `repos.py` | Names of the two repositories of a port, and the card that lets others find it | `revival.json` in that repository |
| `check_private.py` | Searches files and history for private things before anything is published | Nothing |
| `problem_report.py` | A report about a fault in this skill, without private values | One file in the device folder; sends nothing |

`assets/` holds the texts that `device_folder.py` puts into a new folder.

How far these are tested, in the words of promise 8: they run on macOS and Linux with Python 3.9 to 3.14, against simulated devices: two detailed ones, and 95 lighter ones in 13 situations. `kernel_facts.py` also read a real tablet's original kernel. The Windows parts follow that system's documentation and have not been run there. `doctor.py`, `read_device.py` and `copy_system_files.py` also ran on one real phone with Android 6, from a Mac; the last one listed all 2,248 files there and copied 475 of them. `copy_partitions.py` has not run on a real device yet, so treat its first run on one as a trial: start with `--list`, and trust nothing it didn't mark as checked.
