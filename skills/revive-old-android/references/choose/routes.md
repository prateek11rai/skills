# Routes: what is possible for this device

Read this when the device report and the research are done. Pick the best route that the facts support, tell the person what it means in time and risk, and let them choose.

- [The routes](#the-routes)
- [How to choose](#how-to-choose)
- [Route 1: a ready system](#route-1-a-ready-system)
- [Route 2: a generic system image](#route-2-a-generic-system-image)
- [Route 3: a port](#route-3-a-port)
- [Route 4: Linux instead of Android](#route-4-linux-instead-of-android)
- [Route 5: the present system, made pleasant](#route-5-the-present-system-made-pleasant)
- [When to stop at once](#when-to-stop-at-once)

## The routes

| # | Route | When | Work | Risk |
|---|---|---|---|---|
| 1 | **A ready system** | A project, a well-used forum build, or a port someone published exists for this exact model and hardware version | Hours | Low, if their guide is followed exactly |
| 2 | **A generic system image** | It came with Android 9 or newer and can be unlocked. With Android 8, or `ro.treble.enabled` = `true` by an update, it may work | Hours to a day | Low to medium; some parts may not work |
| 3 | **A port** | Nothing fits this model, but something fits its chip: a sibling, the chip maker's own kit, or this device's own kernel under a newer Android | Days to weeks, many sessions | Medium; it can end without a result |
| 4 | **Linux instead of Android** | The chip runs on the standard Linux kernel, and the person's use needs no Android apps | Hours to days | Low to medium |
| 5 | **The present system, made pleasant** | What the person wants already works on it, or nearly; or they don't want the risk or the time; or everything above is closed | An hour | None to low |

Routes 1 to 4 need the backup first, always. Route 5 needs it only if anything is written outside normal settings.

There is no route called "impossible". Before you say that word, read `references/choose/before-saying-no.md`.

## How to choose

First the stop signs at the end of this page. Then ask **what the device is for**, before looking at any system: a wish like "radio in the kitchen" decides more than the chip does.

**Does it do that today, or with one app and an hour of tidying up?** Then recommend route 5, even when the others are open. Test the one app first. Say in a sentence what a newer system would add, and that it stays possible later. A port of many weeks for a kitchen radio is work for you, not help for them. This doesn't hold when they will sign in to accounts, bank or shop on it: an Android without fixes is the wrong place for that.

**"Just as a normal phone, nothing special"** is an answer too, and a common one. It means messages, calls, a browser and an app shop, so look up what those ask for today (`references/choose/choosing-a-system.md`, "For everyday use"). What follows is usually one of these:

- A looked-after system with a current enough Android exists: recommend it.
- Only an old one exists, below what the everyday apps accept or without fixes for years: recommend the device as a **second** phone, for music, photos, reading, an alarm, Wi-Fi calls, and say plainly that it shouldn't be the main one or hold the bank app.
- Ask which operator they use before you promise calls. Where the old 2G and 3G networks are gone, a call needs voice over 4G (VoLTE), and volunteer systems often lack it.

**They don't know yet, or didn't answer?** Don't wait. Give a first recommendation on what the device is good for, say what it assumes, and ask at the end whether that fits.

Otherwise go down these questions; the first "yes" is the route to recommend.

1. Does a build exist for the exact model, and do the board and chips in its thread match the device report? Route 1. That includes a port someone published (`references/finish/repositories.md`).
2. Is `ro.treble.enabled` `true`, and does its maker allow the unlock? Route 2.
3. Did someone port a nearly matching device, or does a relative of the chip run something newer, or did the chip's maker publish a kit, or could this device's own kernel carry a newer Android? Route 3, if the person wants to spend the time. `references/choose/choosing-a-base.md` picks the parts.
4. Does the standard Linux kernel cover the chip, and is the use a reader, a clock, a music box, a small server? Route 4.
5. Otherwise route 5.

**What a missing piece means.** No published kernel source, a dead firmware link or no build for the model closes none of these questions by itself. It adds a task: read the maker's kernel file, search the archives and the board's other names.

**A ready system and a higher limit.** When a ready system exists and a newer kernel would allow a newer Android still, recommend the ready system first: it takes hours, and a port of the kernel takes weeks and can fail. Offer the port as a later project, on top of a device that already works.

**Official and old against unofficial and cared for.** "Official" is a sign, not a proof. An unofficial build with sources, a named author who answers, and a build from this year beats an official one whose last build is years old, if the person's needs work on it. Without sources or answers it is the other way round.

**The person has done the research.** Take it as a good start and say what rests on their word. Check again what the decision hangs on: the build for this exact board, the kernel source, the lock.

Tell the person the route like this: what it is in one line, how long, what can go wrong, what they get at the end, and what the second-best was. If it isn't known yet whether the lock opens, or whether a full copy is possible, name both as conditions: "only if the lock can be opened, and only after a full copy". Then ask.

## Route 1: a ready system

The project's own install page is the instruction, not this skill. LineageOS's wiki has one per device, with the exact commands, the required firmware version and the recovery to use. Your part:

1. Compare their requirements with the device report: model variant, current firmware version, storage layout.
2. Make the backup (`references/protect/backup.md`), run the rehearsal (`references/protect/installing-safely.md`).
3. Unlock if needed (`references/protect/bootloader.md`).
4. Follow their steps exactly and in order. Where they say "now hold these buttons", look for the adb or fastboot command that does the same.
5. Test (`references/finish/test-bed.md`) and write down what works.

**"The installer accepts my phone" proves nothing.** An installer only compares a name, and builders add the names of relatives so that people can try. Before a sibling's build is called fitting, compare the screen's size and chip, the size of the system partition, the touch and camera chips, and look for one owner of this exact model who reports what works.

For an unofficial build from a forum: read the whole thread first, including the last pages. Prefer builds whose author published the device tree and kernel source. A build without sources can't be fixed and can't be checked.

Old builds that a project no longer hosts are in archives (`references/research/what-exists.md`). Check the signature or a checksum from a second source before use.

## Route 2: a generic system image

Devices that shipped with Android 9 or newer have to keep the hardware's files in their own partition and can start a generic Android on top of them. The maker's kernel and driver files stay; only the system changes. Devices from Android 8, and those that got Treble by an update, are built the same way but nobody had to test them: try, don't promise.

Google makes its own generic images for testing apps, and warns that a failed attempt can leave a device that doesn't start and that they can't roll back by themselves. So this route starts only with the original `system` and `vbmeta` in the backup and the way back rehearsed.

- Find out what the device needs: its architecture (`arm`, `arm64`, or 64-bit hardware with 32-bit Android), and whether it has A/B slots.
- Good starting points are the project wikis for generic images, such as TrebleDroid's.
- Which version: at first the one the device came with or one above, because newer images ask more of the maker's kernel. `scripts/kernel_facts.py` on the device's `boot.img` lists what it lacks for each Android, if the kernel carries its settings. A missing `CONFIG_PSI` (from Android 11) rarely stops the start: Android then notices full memory later, which hurts with 2 GB or less. A missing `CONFIG_ANDROID_BINDER_DEVICES`, `CONFIG_SECCOMP_FILTER` or `CONFIG_CGROUP_BPF` usually does stop it.
- What often fails: fingerprint readers, some cameras, VoLTE. Test each part before promising it.
- The maker's `boot` and `vendor` stay untouched, so going back means writing the original `system` again.

## Route 3: a port

The long road, and the one this skill has first-hand experience with. `references/choose/choosing-a-base.md` decides what to start from, `references/port/porting.md` is the method. Three ways in, which can be mixed:

| Way | When |
|---|---|
| **From a sibling** | A device with the same chip or a relative runs the newer Android, with kernel source and driver files |
| **From the chip maker's kit** | The chip's maker, or a maker of small computers with the chip, publishes a newer Android for it |
| **On this device's own kernel** | No fitting kernel source, but driver files that work with the kernel it has. No screen or touch work; one to three Android versions as a rule |

| Needed | If it is missing |
|---|---|
| A full, checked backup, and a proven way back | No port. Get this first |
| Driver files for the target Android version | Aim for the version they exist for. They are closed and can't be rewritten |
| Kernel source for the chip or a relative | Keep the device's own kernel, if that Android can run on it |
| This device's numbers: pins, voltages, timings | Read them out of its own kernel file: `references/port/reading-a-kernel.md` |
| A Linux environment on this computer | `references/port/build-environment.md` |
| A way to start a trial system and get back without hands | Build that first; otherwise every failed start needs the person |
| The person's patience | Days to weeks, in sessions, and the result is not promised |

Say this before starting:

> Nobody has done this for your model, so I would build it from a similar device's system. That takes many sessions over days or weeks. At the end it may work fully, partly, or not at all. Your device's original system stays restorable the whole time. Do you want to try?

Make clear what "partly" can look like: the system runs, but the camera or mobile data doesn't yet.

## Route 4: Linux instead of Android

For chips that the standard kernel covers, mostly older Qualcomm, Allwinner and Rockchip. Nura (postmarketOS until 2026) and Ubuntu Touch list the devices; `references/choose/choosing-a-system.md` has the addresses. The device becomes a small Linux computer: browser, reader, music, terminal, server. Android apps don't run by themselves, and camera or calls often don't work. Say that first, and offer it only when the person's use fits. Where the chip can start from a memory card, it can be tried without changing the device.

## Route 5: the present system, made pleasant

When a newer Android isn't realistic, the device can still become pleasant for one job: a reader, a music player, a clock, a recipe screen. All of this is reversible and needs no unlock:

- **A factory reset from Settings**, after the person removed their accounts, clears years of clutter.
- **Switch off what the maker preinstalled and nobody uses.** `adb shell pm disable-user --user 0 PACKAGE` hides an app, and `pm enable PACKAGE` brings it back. On Android 4 only `pm disable` exists, and it needs root for system apps. Change one at a time and check that the device still starts; never touch the launcher, the settings app, the keyboard or anything named after the system itself.
- **A newer browser.** The built-in one is the reason "the internet doesn't work". Look up first which Android today's browsers still accept; since 2025 Firefox needs Android 8 and Chrome needs 10. Below that, find the newest browser that still supports this version, from its maker's own download page or F-Droid. Old Android also carries an expired certificate list, which breaks many sites whatever the browser; say so.
- **Fewer animations, shorter screen timeout, no background sync** make an old device feel quicker.
- **Be honest about security.** A device without updates since 2015 should not hold banking apps or the main mail account. As an offline reader or player it is fine.

**Or one job in place of all.** A device that is hopeless as a phone can be a good clock, picture frame, recipe screen, music player or remote control. Ask what is missing in their home, and set up exactly that.

## When to stop at once

These end the work before any route, and no route leads around them:

- the person reports, or the device measures, heat while charging or a lifting back: a worn-out battery, which can catch fire. It goes on after a new one. This is a reason to stop, not a question to ask at each step;
- the device isn't the person's, or they can't unlock it, or an employer or school manages it;
- the only way forward gets past a lock that keeps the device with somebody else: screen, account, carrier, lender. The maker's own lock on the bootloader isn't one of these; it has a list (`references/protect/when-the-lock-is-closed.md`);
- the next step would write to an area that can't be backed up first, or there is no way back at all. Here the way back is the task: firmware, a copy, a second owner's copy. Only the write stops, not the search.

> I have to stop here, and this is why: [one line]. What still works: [route 5, if it does]. If you'd rather retire it, an electronics collection point takes it; remove the memory card and reset it first.

Write the reason and the date into the device folder's `log.md`. If the facts change later, the work starts again from there.
