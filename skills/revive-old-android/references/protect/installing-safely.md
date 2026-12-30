# Writing to the device safely

Read this before the first write of any kind: the rehearsal, an unlock, a recovery, a system. These rules come from one real port; each is here because skipping it cost hours or nearly cost the device.

- [Before the first write](#before-the-first-write)
- [A file the person brings](#a-file-the-person-brings)
- [The rehearsal](#the-rehearsal)
- [Never lose the cable connection](#never-lose-the-cable-connection)
- [How every write is done](#how-every-write-is-done)
- [What is written in which order](#what-is-written-in-which-order)
- [A rescue system](#a-rescue-system)
- [The log](#the-log)
- [Quirks of old devices and tools](#quirks-of-old-devices-and-tools)

## Before the first write

All of these are true, or you don't write:

- The backup is complete, checked and sealed, and a second copy exists (`references/protect/backup.md`).
- The person heard the warning and said yes (`references/start/talking-to-the-person.md`).
- They removed their Google and maker accounts in Settings. After a reset, a device that still belongs to an account asks for that account's password before it can be set up; removing the account first avoids that for the rightful owner.
- The battery is above 60 %. Some modes don't charge.
- You know how to get from every mode back to the others without hands: Android, recovery, bootloader. You tried each one.
- You know what you will do if the write fails halfway.

## A file the person brings

They found or downloaded a system and want it installed. Before anything else:

1. Compare the code name in the file's name, and in `META-INF/com/android/metadata` inside the zip, with `ro.product.device` and the board of the attached device. If they differ, it is the wrong file or the wrong phone: say which phone is attached and ask.
2. Find out where it came from. The project's own page, or nothing.
3. Then the list above, unshortened.

**"I'll take the risk."** It is their device, but the risk is only theirs to take once they know it: without a copy and without the maker's firmware, a system that doesn't start leaves a device that can't be repaired. Say that in one sentence, offer what is still open (another way to a copy, a trial start that installs nothing, more searching, cleaning up the present system), and don't do the write yourself.

## The rehearsal

Before anything new goes on the device, prove on its current system that writing and going back work. A rehearsal that fails costs nothing; the same failure with a new system costs the device.

1. **Modes.** From Android: `adb reboot recovery`, then back. `adb reboot bootloader`, then `fastboot reboot`. Note how long each takes and what `adb devices` or `fastboot devices` shows there. On a Mac, each new USB mode may need "Allow accessory" once.
2. **What the bootloader accepts.** `fastboot getvar all`, and for old ones `fastboot oem device-info` or `fastboot oem help`. Some old bootloaders are odd: the one in the tablet behind this skill had `flash` but no `boot`, refused to write `recovery`, and dropped the first command after every reconnect. Find such things now.
3. **A write that changes nothing.** Write the device's own, unchanged recovery image back to the recovery slot, with the method you plan to use later, and read it back. Same bytes in, same bytes out.
4. **The way back.** Where it can be done without harm, restore one area from the backup and compare. At the latest after the first real install, go all the way back once and forward again; "the way back is proven" then means it was done, not assumed.

If the maker published a newer official firmware than the one on the device, don't install it by reflex. It may change the partition layout: on that tablet, the maker's Android 4.4 moved and resized most partitions compared with 4.2, so the two were not interchangeable starting points. Decide the starting layout on purpose.

## Never lose the cable connection

The person turned USB debugging on once, in the first minutes. From then on, every step has to end in a state that this computer can talk to without anyone touching the device.

- **"Always allow from this computer" was ticked**, so the device keeps trusting this computer.
- **A wipe turns debugging off in the maker's Android.** So after an unlock or a reset, never let the maker's Android start again as the next thing. Go from the bootloader straight to something you control that has adb on: a recovery, a rescue system, or the new system.
- **A system you build carries this computer's public adb key** (`adbkey.pub` from the computer's `.android` folder), so debugging is on from its first start, for this computer only. Images made for other people don't carry a key.
- **A second, small system with adb sits in the recovery slot** before the main system is replaced. See [below](#a-rescue-system).
- **The new system gives up by itself.** If Android hasn't finished starting after ten minutes, a start-up script restarts into the rescue system. A build that hangs is then repaired over USB.
- **Don't trust a battery-charging screen.** With the device switched off and charging, adb is usually off and only the power key starts Android. Don't leave a test in that state.

The one honest exception: going back to the maker's original Android. It returns with debugging off, and the person has to turn it on again by hand. Tell them before you go back.

## How every write is done

The same five steps each time, by a script, never by a hand-typed one-liner:

1. **Name the target twice:** by its name and by its place and size, and compare both with the backup's partition table. A raw address that is off by a few megabytes lands in another partition; one wrong start value in a kernel moved every raw access by 8 MB there.
2. **Send, then check the transfer:** take a checksum of the file on the device and compare it with the computer's before anything is written. Cables and old USB stacks do corrupt data.
3. **Write.**
4. **Read back and compare** with what was sent.
5. **Log it** (`scripts/device_folder.py log`), with the file's checksum.

And around them:

- **A run that is cut short must be safe to start again.** The cable will be pulled, the computer will sleep, adb will drop. Write the installer so that the same command continues or starts over cleanly, and test that on a made-up device before it meets the real one (`references/finish/test-bed.md`).
- **Check that the backup belongs to this device** before a destructive step: compare a few areas of the device with the backup file, sector by sector.
- **One adb server, one device, always `-s SERIAL`.** Two programs talking to the device at once break each other's transfers.
- **Leave the cable alone** while something is written. Say so to the person.

## What is written in which order

From what is easiest to undo to what is hardest:

| Order | Area | If it goes wrong |
|---|---|---|
| 1 | Recovery slot | Android still starts. Write it again |
| 2 | Boot slot (kernel) | The recovery or rescue system still starts. Write it again |
| 3 | System | The same |
| 4 | Apps-and-settings area (erase) | Nothing to repair; it is empty by design |
| Rarely | Partition table | A wrong table hides everything behind it. Only with its own yes, and only with a tested installer |
| Avoid | The first bootloader and the start-up chain | The one thing no rescue system can repair. A port almost never needs it: keep the maker's |
| Never | Identity areas | Only ever the person's own copy, to repair them |

Try a new kernel from the recovery slot first, while the main system is untouched. Try a new Android from image files on the shared storage, started by the recovery slot, before it replaces the real one. `references/port/porting.md` describes both.

## A rescue system

Before the main system is replaced, a small system of your own goes into the recovery slot: a kernel that is known to start, a tiny set of tools, and adb with root. It mounts nothing and runs from memory, so it works whatever state the storage is in.

What made it dependable:

- `adb reboot recovery` starts it; so does the main system's own ten-minute watchdog.
- It goes back to Android by itself after fifteen minutes without use, so a device left alone doesn't sit in rescue forever.
- Its own installer, restore and partition tools are on board or are sent when needed.
- It was tried before it was needed: started, used to write and read an area, left.

Where a good recovery such as TWRP exists for the exact model, it does the same job.

## The log

Every step that changes the device goes into `log.md` in the device folder, when it happens:

```sh
python3 scripts/device_folder.py log DEVICE_FOLDER "wrote recovery slot: rescue.img sha256 1a2b..., read back equal"
```

What was written goes into `4-installed/` under the date. When something breaks three sessions later, this is how you know what the device holds.

## Quirks of old devices and tools

- **Android 4's adb reports success for every command.** Ask for text and compare it.
- **`adb root` is forgotten** after a lost connection. Ask `id` again before trusting an empty answer.
- **`adb shell` on old Android rewrites line endings**, which damages binary data, and `adb exec-out` needs Android 5. Use `adb pull` and `adb push`.
- **Old `dd` lacks `conv=notrunc` and `conv=fsync`.** Use a busybox you brought, and read its messages.
- **A Mac can miss a device coming back** after a restart and keep a dead entry. `adb kill-server` and replugging help; a small USB reset program can do it without hands.
- **The standard fastboot tool may not get along with an old bootloader.** Try a query before a write. If it hangs, the fault may be the tool's timing, not the device.
- **macOS claims some chips' service ports with its own serial driver**, so USB tools get "access denied" unless they go through that serial port.
- **A killed service-mode run can leave the device hung** with nothing on the screen. Holding the power key for ten seconds or more resets most devices. That is a moment where hands are needed: avoid killing such runs.
- **Android doesn't notice a changed system app after an update that keeps data.** It trusts a cache in `/data/system/package_cache`. Clear that folder whenever the system is replaced and data is kept.
- **Don't leave `/system` writable.** Android's own tools then drop compiled files into it, and the next comparison shows changes nobody made.
