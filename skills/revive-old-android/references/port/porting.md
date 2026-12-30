# Porting a system from a sibling device

Route 3 in `references/choose/routes.md`: no system exists for this model, and `references/choose/choosing-a-base.md` has settled which kernel, driver files and Android to start from. This is the method that took a 2014 MediaTek tablet from Android 4.2 to 8.1 without a build server and without anyone holding a button. Read `references/protect/installing-safely.md` first; `references/port/hardware-checks.md` goes with it.

- [The idea](#the-idea)
- [What you need before starting](#what-you-need-before-starting)
- [Step 1: know the hardware from the original system](#step-1-know-the-hardware-from-the-original-system)
- [Step 2: a rescue system and a way to see failures](#step-2-a-rescue-system-and-a-way-to-see-failures)
- [Step 3: the kernel](#step-3-the-kernel)
- [Step 4: assemble Android instead of compiling it](#step-4-assemble-android-instead-of-compiling-it)
- [Step 5: trial starts beside the original](#step-5-trial-starts-beside-the-original)
- [Step 6: replace the original](#step-6-replace-the-original)
- [Step 7: make everything work, then lock it down](#step-7-make-everything-work-then-lock-it-down)
- [Traps](#traps)

## The idea

The versions below belong to the example. For another device `references/choose/choosing-a-system.md` gives the target, and it may be this year's Android.

Android is built for one device at a time, because screen, touch, graphics, radio and cameras each need their own drivers. But most of Android is the same on every device. So:

- the **kernel** is rebuilt from a sibling's source, with this device's screen, touch and wiring put in;
- the **closed driver files** come from the sibling, for the Android version the sibling runs;
- **Android itself is not compiled.** A finished, official build for some other device with the same processor type and Android version is taken apart; that device's drivers come out, this chip's go in.

On that tablet, 90 % of the finished system's files stayed exactly as LineageOS published them. A build took twenty seconds on a laptop. The usual advice, "you need a Linux server with 200 GB to build Android", was wrong for this job.

| Part | What happens to it | Compiled? |
|---|---|---|
| Android: the system and its apps | A finished build is unpacked, changed, packed again | No |
| Closed driver files | Put in as they are; a few get a small, noted patch | No |
| Kernel, from a sibling | Built from source with this device's drivers and values | Yes, in minutes |
| Kernel, when the device's own can stay | Used as it is, or only its start-up files are changed | No |
| Small helper libraries | A few dozen lines each, between old driver files and new Android | Yes, in seconds |

So call the result what it is: a **port of a finished system**, not a ROM built from source. Say it on the front page of the repository too, with the name of the build it started from.

When would compiling all of Android be right? For an official build in a project such as LineageOS, or a change deep in Android that can't be made in a finished file. Both are other projects, with a big computer and weeks of work. This skill doesn't lead there. If a port seems to need it, look for another finished build first.

## What you need before starting

| Thing | Where it came from in the example |
|---|---|
| Kernel source for the chip family, for the target Android | A developer's port of Android 8.1 to a phone with nearly the same chip |
| Closed driver files for that chip and Android version | The same developer's vendor repository |
| A finished official system of that Android version for any device with the same processor type and a similar layout | LineageOS's last official 15.1 build for a well-known phone, from an archive, signature checked |
| The original kernel as a file | `boot.img` from the backup and from the maker's firmware |
| A way to start something new and get back without hands | The recovery slot and `adb reboot recovery` |

Why that finished system fitted: same Android version as the driver files, 32-bit ARM like the tablet, and drivers kept in folders inside the system instead of a separate partition, which the tablet doesn't have. Check the same three things for yours.

A sibling is close enough when the chip is the same or its tablet/phone twin, and the kernel version of its port is one that the driver files were made for. It will still differ in everything outside the chip: screen, touch chip, sensors, cameras, battery, pins.

## Step 1: know the hardware from the original system

Before writing a line, collect what the device has, from the running original system and from the original kernel file. Put it into `2-research/hardware.md`:

- every chip with its bus, address and pins: screen, the chip in front of the screen if there is one, touch, sensors, cameras, radio, power;
- screen size and timings;
- battery: voltage it is charged to, charging currents, capacity table;
- processor speeds and voltages;
- the storage layout with exact offsets and sizes;
- how the bootloader starts things, and what it passes to the kernel.

The maker rarely publishes the kernel source for a no-name device. The kernel file still tells everything, and `references/port/reading-a-kernel.md` is the way to get it out: the free facts first, then the drivers' steps, then a comparison that proves the new driver does the same before it ever runs. In the example that comparison found wrong values that "it works" would never have shown.

Never guess a pin, a voltage or a delay, and never keep the sibling's. On that tablet the sibling's speaker pin powered the screen, and its camera power pin was the touch chip's interrupt.

## Step 2: a rescue system and a way to see failures

Two things come before any new kernel is tried:

**A rescue system in the recovery slot** (`references/protect/installing-safely.md`): the original kernel, known to start, with a tiny tool set and adb. First it serves to copy and write; later it catches every failed start.

**A way to read a start that failed.** A new kernel that doesn't start shows a black screen, and old tablets have no serial port you can reach. Look for memory that survives a restart: many original kernels keep their log in such memory and show the previous start's log after a reboot (`/proc/last_kmsg`, or `pstore`). Make the new kernel write its log to the same place in the same format, from its very first lines. Then the loop is: start the new kernel from the recovery slot, let it fail, restart into the old system, read what happened. This turned "black screen" into a readable log, three times in a row. `references/port/failed-starts.md` says how to read it.

## Step 3: the kernel

Started from the recovery slot only; the original system stays untouched and one `adb reboot` away.

Bring things up in this order, because each needs the ones before:

1. It unpacks and reaches its log.
2. USB and an adb shell in a tiny test system.
3. Storage: every partition visible, and the partition table in its log equal to the original's. **Nothing may write to a raw storage address before this matches.** Switch off anything in the sibling's kernel that writes to raw addresses by itself, such as a maker's crash reporter.
4. Screen. See `references/port/hardware-checks.md` for finding out why a screen is black without looking at it.
5. Touch, keys.
6. Wi-Fi, sound, sensors, cameras, radio.
7. Sleep and waking, without the cable.
8. Battery and charging numbers, compared with the original.

Also needed, on old kernels under a newer Android: features the newer Android assumes. For Android 8.1 on a 3.10 kernel these were the 64-bit binder protocol on a 32-bit processor, per-app views of the shared storage, and ambient capabilities. Each was a small backport, found one failed start at a time.

`references/port/build-environment.md` sets up the Linux part. Build in a container or small Linux VM with the compiler the kernel was written for; old kernels don't build with today's. Unpack the source inside Linux: kernel trees contain file names that differ only in upper and lower case, which a Mac's or Windows' file system merges.

## Step 4: assemble Android instead of compiling it

One script takes the finished system and produces this device's:

```
finished system → unpack → take out → put in → edit → system image
```

| Action | What |
|---|---|
| Take out | The other device's drivers and services, features this device doesn't have (so apps don't offer what can't work), its updater, which would offer the other device's system |
| Put in | The chip's closed driver files, only the ones needed, found by following which file asks for which; settings; small libraries of your own |
| Edit | Single values inside finished files: a device path, a name, now and then a few machine instructions |
| Renew | What has aged since the build: the browser engine, the list of trusted certificate authorities |

Rules that kept it sane:

- **Every edit to a finished file states what must be there before.** If the script finds anything else, the build stops instead of guessing.
- **Every download is fixed to one version and a checksum.** The same inputs give the same files every time, and a list of all files with checksums ships inside the system.
- **Small libraries stand between old driver files and new Android.** Closed files made for Android 5 or 7 call functions that Android 8 no longer has. A few dozen lines that answer those calls are easier than finding newer closed files, which often don't exist.
- **Driver files come in sets.** Files from two sets rarely work together; note which set works and where it came from.
- **A closed file may be patched, with care:** each place with its reason, and the bytes that must be there before.

## Step 5: trial starts beside the original

Before the original Android is replaced, the new one starts next to it:

- system and data are **image files on the shared storage**;
- the ramdisk in the recovery slot mounts them and starts Android from there;
- the original system's partitions are locked read-only meanwhile;
- `adb reboot` returns to the original Android in under a minute.

Dozens of starts happened this way with nothing at stake. Home screen, apps, Wi-Fi and touch were all working before the first destructive step.

## Step 6: replace the original

Only now, and only after the person's yes (`references/start/talking-to-the-person.md`). An installer script:

1. checks that the backup belongs to this device;
2. writes the boot slot, then the layout if it must change, then the system, then empties the apps area;
3. copies what the new system needs from the backup's identity areas into its own place (radio calibration, hardware addresses) without opening the original areas for writing;
4. reads back every part;
5. can be cut short at any point and started again.

Then go back to the original once, with the restore script, and forward again. After that the way back is proven.

Updates from then on keep apps and files, and send only what changed: comparing a file list with checksums made an app update take five seconds and a kernel update under two minutes, instead of a ten-minute full install.

## Step 7: make everything work, then lock it down

- Work through the hardware part by part with `references/port/hardware-checks.md`, and keep a status page with one row per part: works, runs, not working, and how it was checked.
- **Default to everything on.** What the device has should work in the full build. Leaving things out belongs to the lighter build (`references/finish/small-build.md`).
- **SELinux enforcing** comes late, but before calling it done. Collect refusals from the log, write rules, and start every variant of the build afterwards: one passed everything while another hung at start because one more service needed a rule.
- Run the test bed with enforcing on, without the cable for sleep, and after a cold start.

## Traps

Each of these cost hours once.

- **Simulated input proves nothing about a driver.** Injected taps and made-up sensor values skip the driver. Rotation and swiping were both "fine" this way, and both wrong.
- **Something that works can still have the wrong numbers.** The battery charged and showed a level, with the sibling's settings: 0.15 V too high. Compare tables and limits with the original, not only behaviour.
- **Test the way people use it.** A cable keeps the device awake, so nothing tested over USB ever slept. Three releases passed every test and restarted within seconds of their first real sleep.
- **A library loaded by Android's main process can stop the whole system.** Try a new closed library in a small separate program first.
- **A register that reads back as changed proves nothing** until the hardware has taken it over. Measure the effect.
- **The parts of Android rely on each other without checking.** Removing one feature made an unrelated service crash at every start. After removing anything, watch the crash log.
- **A folder without a security label is closed to everyone** once SELinux enforces. Let the build stop when a file has none.
- **"No refusals in the log" doesn't mean nothing broke.** The line may have left the short log already. Check right after a start.
- **The maker's log is cut short** by Android as "chatty". Raise the log's size and turn that off while debugging.
- **Camera tests take pictures of people.** Use the back camera and numbers.
- **Two versions of the original system may turn things in different places:** one rotates touch in the driver, the other in Android. Know which one you copied from.
- **A start-up program can pass nonsense to the kernel.** One passed a refresh rate of 1,000,000; Android believed it and drew without timing.
- **New kernel files must be committed** if the build sends a diff to a VM. Otherwise they are silently missing.
- **Reading some status files changes behaviour.** One battery file stopped charging until the next start when read. Know what a file does before reading it in a loop.
