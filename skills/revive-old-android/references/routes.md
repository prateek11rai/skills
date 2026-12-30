# Routes: what is possible for this device

Read this when the device report and the research are done. Pick the highest route in the table that the facts support, tell the person what it means in time and risk, and let them choose.

- [The routes](#the-routes)
- [How to choose](#how-to-choose)
- [Route 1: a ready system](#route-1-a-ready-system)
- [Route 2: a generic system image](#route-2-a-generic-system-image)
- [Route 3: a port from a sibling](#route-3-a-port-from-a-sibling)
- [Route 4: stay and clean](#route-4-stay-and-clean)
- [Route 5: stop](#route-5-stop)
- [Which Android version to aim for](#which-android-version-to-aim-for)

## The routes

| # | Route | When | Work | Risk |
|---|---|---|---|---|
| 1 | **A ready system** | A project, a well-used forum build, or a port someone published exists for this exact model and hardware version | Hours | Low, if their guide is followed exactly |
| 2 | **A generic system image** | The device came with Android 8 or newer (`ro.treble.enabled` is `true`) and can be unlocked | Hours to a day | Low to medium; some parts may not work |
| 3 | **A port from a sibling** | Nothing exists for this model, but a device with the same chip has a newer Android, public kernel source and driver files | Days to weeks, many sessions | Medium; it can end without a result |
| 4 | **Stay and clean** | Nothing newer is realistic, or the person doesn't want the risk | An hour | None to low |
| 5 | **Stop** | The device can't be read at all, or isn't safe to work on | None | None |

Routes 1 to 3 need the backup first, always. Route 4 needs it only if anything is written outside normal settings.

## How to choose

Go down these questions; the first "yes" is the route.

1. Is the device unsafe or not theirs (swollen battery, locked out, managed)? Route 5.
2. Can nothing be read: no USB debugging, no service mode for its chip, no firmware anywhere? Route 5.
3. Does a build exist for the exact model, and do the board and chips in its thread match the device report? Route 1.
4. Did it ship with Android 8 or newer, and is unlocking officially possible? Route 2.
5. Did someone already publish a port for this model or board (`repositories.md`)? Route 1 if it matches, route 3 with a head start if it nearly does.
6. Is there a sibling with all three: a newer Android, kernel source for the chip family, and driver files for that Android version? Route 3, if the person wants to spend the time.
7. Otherwise route 4.

**A ready system and a higher limit.** When a ready system exists and a newer kernel would allow a newer Android still, recommend the ready system first: it takes hours, and a port of the kernel takes weeks and can fail. Offer the port as a later project, on top of a device that already works.

**The person has done the research.** Take it as a good start and say what rests on their word. Check again what the decision hangs on: the build for this exact board, the kernel source, the lock.

**The person names a version.** Compare it with `ceiling.py`. If it is above the limit, say so with the one reason that decides it, and what is realistic instead.

Things that push a device down a route:

- **The bootloader can't be unlocked** and no service mode exists: routes 1 to 3 are closed. Route 4.
- **No full backup can be made:** routes that write identity areas or the layout are closed. A route that only replaces `boot`, `recovery` and `system`, with the maker's firmware as the way back, can still be offered, with that weakness said plainly.
- **Under 1 GB of memory:** a newer Android will run worse than the old one. Say so; route 4 may serve them better.

Tell the person the route like this: what it is in one line, how long, what can go wrong, what they get at the end. Then ask.

## Route 1: a ready system

The project's own install page is the instruction, not this skill. LineageOS's wiki has one per device, with the exact commands, the required firmware version and the recovery to use. Your part:

1. Compare their requirements with the device report: model variant, current firmware version, storage layout.
2. Make the backup (`backup.md`), run the rehearsal (`installing-safely.md`).
3. Unlock if needed (`bootloader.md`).
4. Follow their steps exactly and in order. Where they say "now hold these buttons", look for the adb or fastboot command that does the same.
5. Test (`test-bed.md`) and write down what works.

For an unofficial build from a forum: read the whole thread first, including the last pages. Prefer builds whose author published the device tree and kernel source. A build without sources can't be fixed and can't be checked.

Old builds that a project no longer hosts are in archives (`research.md`). Check the signature or a checksum from a second source before use.

## Route 2: a generic system image

Devices that shipped with Android 8 or newer keep the hardware's files in their own partition and can start a generic Android on top of them. The maker's kernel and driver files stay; only the system changes.

- Find out what the device needs: its architecture (`arm`, `arm64`, or 64-bit hardware with 32-bit Android), and whether it has A/B slots.
- Good starting points are the project wikis for generic images, such as TrebleDroid's.
- What often fails: fingerprint readers, some cameras, VoLTE. Test each part before promising it.
- The maker's `boot` and `vendor` stay untouched, so going back means writing the original `system` again.

## Route 3: a port from a sibling

This is the long road, and the one this skill has first-hand experience with. `porting.md` is the method. Offer it only when all of these are true:

| Needed | Why |
|---|---|
| A full, checked backup, and a proven way back | Dozens of trial starts follow |
| A sibling with the same chip family that runs the target Android | Its kernel and driver files are the base |
| A Linux environment on this computer (`build-environment.md`) | Old kernels build only there |
| Public kernel source for that sibling | The kernel has to be rebuilt for this device's screen, touch and wiring |
| The driver files for the target Android version | They are closed and can't be rewritten |
| A way to start a trial system and get back without hands | Otherwise every failed start needs the person |
| The person's patience | Days to weeks, in sessions, and the result is not promised |

Say this before starting:

> Nobody has done this for your model, so I would build it from a similar device's system. That takes many sessions over days or weeks. At the end it may work fully, partly, or not at all. Your device's original system stays restorable the whole time. Do you want to try?

Make clear what "partly" can look like: the system runs, but the camera or mobile data doesn't yet.

## Route 4: stay and clean

When a newer Android isn't realistic, the device can still become pleasant for one job: a reader, a music player, a clock, a recipe screen. All of this is reversible and needs no unlock:

- **A factory reset from Settings**, after the person removed their accounts, clears years of clutter.
- **Switch off what the maker preinstalled and nobody uses.** `adb shell pm disable-user --user 0 PACKAGE` hides an app, and `pm enable PACKAGE` brings it back. On Android 4 only `pm disable` exists, and it needs root for system apps. Change one at a time and check that the device still starts; never touch the launcher, the settings app, the keyboard or anything named after the system itself.
- **A newer browser.** The built-in one is the reason "the internet doesn't work". Find the newest browser that still supports this Android version, from its maker's own download page or F-Droid. Old Android also carries an expired certificate list, which breaks many sites whatever the browser; say so.
- **Fewer animations, shorter screen timeout, no background sync** make an old device feel quicker.
- **Be honest about security.** A device without updates since 2015 should not hold banking apps or the main mail account. As an offline reader or player it is fine.

## Route 5: stop

Stopping is a result, and for some devices the right one. Stop when:

- the battery is swollen or the device gets hot while charging;
- the device isn't the person's, or they can't unlock it;
- USB debugging can't be turned on by any documented means, and the chip has no service mode that the tools in `chip-families.md` can reach;
- no firmware, no kernel and no sibling can be found, so even a failed experiment couldn't be undone;
- the only way forward writes to areas that can't be backed up first.

Say it plainly, and say what is still possible:

> I have to stop here. I can't read your device's own software in any way, and without that copy every further step would be a gamble with no way back. What still works: [route 4, if it does]. If you'd rather retire it, an electronics collection point takes it; remove the memory card and reset it first.

Write the reason and the date into the device folder's `log.md`. If the facts change later, for example a tool gains support for the chip, the work can start again from there.

## Which Android version to aim for

The newest that works fully on this device or a sibling, never a favourite. `choosing-a-system.md` has the method, the limits by kernel and memory, and the list of systems. A device from 2018 or later can often run this year's Android.
