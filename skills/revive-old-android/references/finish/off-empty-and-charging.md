# Off, empty and charging: what happens before Android

Read this when a new system runs and before the device is left to run flat; when the person wants other pictures at the start or while it charges; or when it doesn't charge from one charger but does from another.

- [Who draws what](#who-draws-what)
- [What the bootloader does with an empty battery](#what-the-bootloader-does-with-an-empty-battery)
- [Replacing the pictures](#replacing-the-pictures)
- [Testing it](#testing-it)
- [It charges here but not there](#it-charges-here-but-not-there)

## Who draws what

Four programs, one after the other. Android's own animation is the last of them, so replacing that alone leaves the maker's logo everywhere else.

| When | Program | Where its pictures are |
|---|---|---|
| The first moment | The first bootloader | None. It only decides why the device woke: key, cable, restart |
| Logo; the first battery picture; "battery low" | The bootloader (`lk`, `uboot`, `aboot`...) | Its own area, `logo` or `splash`, or inside the bootloader itself |
| Switched off, cable in | A small Android that runs only `charger` | `res/images/charger/` in the start image or in the system |
| Android starts | `bootanimation` | `/system/media/bootanimation.zip` |

A port usually keeps the maker's bootloader, so the first two keep behaving as the maker wrote them, whatever Android runs above.

## What the bootloader does with an empty battery

Find it out before the first empty battery does. Nothing here writes; work on the backup's copy.

1. **Texts.** Search the bootloader for `bat`, `charg`, `low`, `power off`, `boot mode`. They name the cases it knows.
2. **The limit.** Find the code that uses the text about the battery's voltage (`references/port/reading-a-kernel.md` has the method). The number compared just before it is the limit.
3. **The modes.** The bootloader hands the kernel a number for "charging while off". The kernel's source and `androidboot.mode=charger` show whether both mean the same.

What this found on the tablet the skill comes from:

| Battery | Cable | Power key | The maker's bootloader |
|---|---|---|---|
| Any | Put in while off | No | Battery picture, then the charging program |
| 3.449 V or less | Power arrives | No | The same, in a special mode for low batteries |
| 3.449 V or less | None, or no power arrives | Pressed | **Switches off again and shows nothing** |
| Above that | None | Pressed | Starts Android, which switches off a few minutes later |

The last two look like a broken device to its owner. Tell them, in the hand-over: after it ran empty, leave it on the charger for half an hour before pressing anything.

## Replacing the pictures

Only the area with the pictures is written, never the bootloader. If the pictures are inside the bootloader, leave them. If the bootloader checks signatures, find out first whether that area is checked too.

1. Copy the area and take it apart. Look at every picture, and note number, size, colour format and direction. They are often stored turned by a quarter.
2. Learn which one is shown when. A bootloader may fill a battery with a bar, row by row, at fixed places: the new picture needs its battery exactly there.
3. Replace pictures; keep their number, order and sizes. Pack, and check that it fits into the area.
4. Take the packed area apart again and compare, before writing.
5. Write only this area, read it back, compare. Keep the maker's for the way back.

On that MediaTek tablet: 512 bytes of header (`88 16 88 58`, length, `LOGO`), then a count, the total length, one start position for each picture, and the pictures, each packed with zlib, 16 bits a colour. Number 0 is the logo, 25 to 35 are steps of charging, 37 is full. Its [`install/logo.py`](https://github.com/prateek11rai/android_device_iball_7271hd70/blob/main/install/logo.py) does all five steps. Other makers use other formats: check yours, don't assume this one.

`charger` has its own pictures. `battery_scale.png` holds several steps in one file, line by line: line 1 of each step, then line 2 of each. Its number of steps must stay the same.

Use pictures the person made or may use.

## Testing it

adb is usually off while a device charges switched off. What still works:

- **The last kernel log.** After the next start, `/proc/last_kmsg` or `/sys/fs/pstore` holds the end of the charging time: which kind of charger was found, its voltage, the current. A restart keeps it; losing all power erases it.
- **Android's battery history,** `dumpsys batterystats`: each start and end, level, voltage, and `plug=none`, `usb` or `ac`. It doesn't see the time switched off.
- **The screen's memory,** saved by a start script and read afterwards, shows the picture without a person.

These are separate tests, and each can fail alone:

| Test | With a computer's port | With a wall charger |
|---|---|---|
| Running, cable in: `plug` and current are right | | |
| Off, cable in: picture, and the level rises | | |
| Off, charging, power key: Android starts | | |
| Run empty until it switches off, then cable in | | |

"Charges" from a computer says nothing about the wall: the device must recognise another kind of charger and takes another current.

**The level shown may be wrong after a charge** when the device has no current sensor. Compare: hours × current ÷ capacity. On that tablet 2.4 hours with 470 mA are about 38 % of the battery, and it went from 1 % to 67 %.

## It charges here but not there

Ask the log what the device saw, before changing any software.

| It says | Means | Next |
|---|---|---|
| `plug=none` while the person had it plugged in | No power reached the device, or it wasn't recognised | Below |
| `plug=ac` or `usb`, voltage rises | It charges, perhaps slowly | Time and patience |
| Plugged, voltage falls | It uses more than it gets | Screen off, a stronger charger, a shorter cable |
| Plugged, charging stops by itself | Heat, a limit, or a timer | The kernel log names it |

For `plug=none`, change one thing at a time: the socket's switch, the cable, the charger, how firmly the plug sits. A cable from USB-C to an old plug can lack a small part that a USB-C charger waits for; it then gives no power at all, while the same cable works on an ordinary USB-A port. If another device charges with the same charger **and** cable, and this one still says `none`, look at the driver that recognises chargers.

**Don't clear the software too early.** Charging from a computer doesn't show that the new system recognises a wall charger. Until one has worked with it once, say "probably the charger or the cable; the software isn't tested with a wall charger yet".

**"Too much voltage" is rarely it.** A USB charger gives 5 V until a device asks for more, and old devices can't ask. The ampere number on it is the most it can give; the device takes only what it wants. A damaged charger, or one that isn't USB, is another matter: don't use it.

If swelling, heat or a smell is reported or measured: unplug it, and stop. The warning itself is given once, at the start; don't repeat it here.
