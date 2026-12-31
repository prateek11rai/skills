# When the device doesn't start

Read this when the person's device shows a black screen, a menu with small text, or a logo that never ends, before any of your own work. If it went black after you wrote something to it, this is the wrong page: `references/port/failed-starts.md`. Such a device often still holds things they need, so the order here is: safe, harmless, then stop and think.

- [First, in every case](#first-in-every-case)
- [Black screen](#black-screen)
- [A menu with small text](#a-menu-with-small-text)
- [A logo that never ends](#a-logo-that-never-ends)
- [When the harmless things didn't help](#when-the-harmless-things-didnt-help)

## First, in every case

- Say once, before it is charged: "If its back or screen is lifting, or it gets hot, don't charge it and tell me." If it was said before, leave it out. If something is lifting: unplug it, don't charge it, stop.
- Ask whether it is theirs, what they still need from it, and what happened just before: a fall, water, an update, a flat battery, months in a drawer.
- Say which menu entries never to choose: wipe, erase, format, factory reset, unlock. Each can delete everything, and many guides suggest them first.
- Don't promise that it comes back, and don't promise the files.
- See what is on USB with `python3 scripts/doctor.py`. It sends nothing to the device's storage.

## Black screen

Harmless things, in this order:

1. Charge it from a wall charger for an hour, on a hard surface, in sight. An empty old battery may show nothing for the first half hour, and a device that is started too early switches off again at once: leave the power key alone in that time. A phone that lay in a drawer for months is nearly always this case, so begin here and not with cables and drivers. Still nothing? Try another charger and cable, or a computer's port. `references/finish/off-empty-and-charging.md` has the reasons.
2. Hold the power key for 15 to 30 seconds, let go, then press it normally.
3. The same with another cable and charger.
4. If the battery can be taken out: out for a minute, back in.

Then look at USB again:

| On USB | Means |
|---|---|
| Nothing | No power, or the board is dead. A repair shop's question, not a software one |
| A phone, or debugging | Android runs; the screen or its cable is broken. Files can still be copied if the person can unlock it |
| The chip's service mode, for a second or two | Normal for many MediaTek devices at power-on |
| The chip's service mode, and it stays | The first program on the storage doesn't start: damaged software, damaged storage, or a stuck key. `references/research/which-chip.md` says what that mode is. It is a place to stop and research, not to try tools |

## A menu with small text

This is the bootloader or the recovery. The software is mostly fine, and nothing is lost yet.

1. Read which one it is: `fastboot devices` or `adb devices`.
2. A plain restart erases nothing and is allowed without a backup: `fastboot reboot`, or "Reboot system now" on the screen.
3. If it returns to the menu, suspect a stuck volume key: take off the case, press each volume key a few times, pull the battery if it comes out, start with the power key alone and no cable.
4. Read what the bootloader says about itself (`references/protect/bootloader.md`, "Reading the lock"). Write its answers down.

## A logo that never ends

1. Wait 20 minutes once. After an update or a full storage the first start is slow.
2. Restart by holding the power key.
3. Take out the memory card and the SIM, and try again.
4. Look for safe mode on this model. It leaves out the installed apps and deletes nothing.
5. If `adb devices` lists it, a log says what fails: `adb logcat -d`.

## When the harmless things didn't help

Now it is a choice, and it belongs to the person:

- **They need the files.** Stop here. Every software repair from this point can erase them. A data recovery service comes before any repair.
- **They don't.** The maker's own recovery offers a reset, which erases everything and often helps. Beyond that it is the normal path: research, the maker's firmware for the exact model, a way back, then a write.
