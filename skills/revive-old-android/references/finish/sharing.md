# What may become public

Read this before anything goes online. Where repositories live and how they begin is in `references/port/starting-the-repositories.md`; publishing and pull requests are in `references/finish/repositories.md`.

- [What a good device repository has](#what-a-good-device-repository-has)
- [Before anything becomes public](#before-anything-becomes-public)
- [Closed files and firmware](#closed-files-and-firmware)
- [Releases](#releases)
- [Offering it to other projects](#offering-it-to-other-projects)

## What a good device repository has

- **this skill named in the first line of the front page,** in the device and the kernel repository, with its link and the install command. Someone who finds the port then knows how it was made, and that their own old device can have the same;
- a front page that says what it is, for which exact model, what works, and how to install, in words for owners, not developers. It says that Android was not built from source: which finished build was unpacked, changed and packed again, and that the kernel was compiled, if it was. It warns before the install steps: only this model, everything is erased, something can go wrong;
- `revival.json`, the card that lets others find and compare it;
- one page each for: how it is made, hardware, status, installing, building, development traps;
- a guide for coding agents: what can't be undone first, then the checks, then where things go;
- a test bed: one command that runs every test, checks for each part of the device, simulated tests for the scripts that write to it, and in the kernel repository a comparison with the original values;
- the exact kernel commit it was tested with, and only ever a published one;
- a licence. A kernel is GPL 2.0, as Linux is, and whoever gets the built kernel, friends included, has a right to its source. For the device repository MIT is a good default;
- nothing private, see next section.

`python3 scripts/repos.py start` puts all of this into a repository as starter files, and `python3 scripts/repos.py check REPO` says what is still open.

## Before anything becomes public

Publishing can't be taken back. What was pushed counts as known to others, even after it is deleted.

**Never in a repository, a release, an issue or a picture:**

- the backup or anything cut from the device's storage: IMEI, serial numbers, radio calibration, hardware addresses, SIM and operator details, Wi-Fi names and passwords, accounts;
- anything about the person or their computer: real name, private e-mail, employer, home folder paths, computer name, keys;
- pictures of people, and screenshots that show any of the above.

**Check by program, not by eye:** `python3 scripts/check_private.py DEVICE_FOLDER REPO` learns the device's own values (serial, IMEI, addresses) and the computer's (user name, host name, home path), and searches every file, every version in the history and every commit message for them. Give it the folder of a release package too, unpacked. Run it before the first push, and again before each push and each release. A false alarm gets a narrow `--allow`, never a skipped check.

A program can't read pictures. Look at each one.

Use an e-mail address for commits that the person is happy to see public; the hosting site's no-reply address works.

If something private was committed: tell the person before anything else, and don't push. If it was already pushed, removing it doesn't undo it; say so.

## Closed files and firmware

- **Closed driver files** belong to the chip's maker. Ports usually ship them because nothing works without them, and projects such as LineageOS keep them in separate repositories for that reason. Keep them in one folder, unedited where possible, with a note of where each came from. Tell the person plainly that these files are not theirs to license.
- **The maker's firmware** is under no open licence either. It often survives only on file-sharing sites, so keeping a copy available has real value for other owners; it belongs in a release entry marked as an archive, not in the repository's history, with checksums and where it came from.
- **A copy read from one device** may be shared only after every area that is unique to that device was left out, and the rest was searched for its numbers.
- **Kernel changes keep their origin.** Drivers written from what the original kernel does describe behaviour: pins, values, delays. No original code is copied in.

## Releases

A tag alone isn't a release; people look under "Releases" and find nothing.

- Every version is a release with the images, their checksums and a short text: what is new, how it was checked, what was not checked.
- Kernel and device releases carry the same version number.
- Release images are built from the committed state, **without the builder's adb key**: USB debugging is off until the owner turns it on.
- Before uploading: all tests, the privacy search over the packages, and a comparison with the previous release that lists what changed.
- After uploading: download it as a stranger would, check the sums, open every link.
- Keep old releases, and put a warning on any with a known danger ("charges the battery too high; take the newest").
- State what installing does in the first lines: it erases the device, it is only for this exact model, a backup comes first.
- **Friends with "the same" device** go through the same path, shorter: compare board and chip names first, because the same box can hold different parts; then their own backup from their own device; then install. Never give one person's backup to another: it carries the first device's identity.

## Offering it to other projects

- **An official build** from a project such as LineageOS needs more than a working port: a version they still build, everything from the original system working, security rules enforcing, and a system compiled from source. An assembled system for a long-dropped Android version doesn't qualify, and that is fine: an unofficial port is a real thing.
- **Single fixes travel further than whole ports.** A backported kernel feature or a fix to a shared library helps every device with that chip. Offer those to the kernel or tree they came from.
- **Read the project's rules on AI-written contributions first.** They differ widely. LineageOS publishes rules that require a person to understand and answer for every change. The postmarketOS project (renamed Nura in 2026) forbids generative AI in contributions altogether. Never submit in the person's name without them having read the change and agreed.
- **Keep it short.** Maintainers of old code have little time; a small change with a clear reason and a test gets read.
- A bug found in an app along the way belongs in that app's own project, with the smallest example that shows it.
