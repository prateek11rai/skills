# When a new system doesn't start

Read this when a device fails to start after something new was written to it, a ready system or a trial of your own: a black screen, a logo that never ends, a restart by itself. For a device that failed before any of your work, see `references/start/when-it-doesnt-start.md`.

- [The rule](#the-rule)
- [First: get the log](#first-get-the-log)
- [How far did it get](#how-far-did-it-get)
- [Reading a kernel log](#reading-a-kernel-log)
- [Reading Android's start](#reading-androids-start)
- [A black screen that isn't dead](#a-black-screen-that-isnt-dead)
- [Faults that came up, and their causes](#faults-that-came-up-and-their-causes)

## The rule

**No second try without new knowledge.** A black screen looks the same for a hundred causes. Trying the same image again, another random image, or three changes at once teaches nothing and wears out the way back. Each start answers one question, and you know the question before you start it.

Go back to the original system after every failure. If it still starts, nothing is lost, and most logs are read from there.

## First: get the log

| Where | How | When |
|---|---|---|
| Memory that survives a restart | On the original or rescue system: `/sys/fs/pstore/console-ramoops`, `/sys/fs/pstore/dmesg-ramoops-0`, `/proc/last_kmsg` | Most phones; the first place to look |
| The same memory, prepared by you | Read in the original kernel where it keeps its log and in which form, and let the new kernel write there from its first lines | Old devices whose new kernel knows nothing about it. Worth a day: it turned "black screen" into a readable log three times in a row |
| USB | Does the computer see the device? `adb` answers when Android's start got far enough | Always look, before anything else |
| A file | Let the rescue system's start-up script write `dmesg` to the storage | The kernel runs, the screen doesn't |
| A serial port | Test points on the board | Last resort; the device has to be opened |

**Finding that memory in an old kernel.** Three places name its address and size: the hardware description (a `ramoops`, `ram_console` or `reserved-memory` entry), the start line (`/proc/cmdline`, words like `ramoops.mem_address`), and `/proc/iomem` on the running original. In kernels without a hardware description it is a fixed number in the board's code: read the function that sets up `ram_console` or `persistent_ram` (`references/port/reading-a-kernel.md`). The form is in the public source of any kernel of the same age and chip maker: a short header with a signature, a start and a length, then plain text. Test it before you need it: let the original write, restart, and see whether you find its text at that address.

**No log, and no way to get one? Then building that way is the next task, not the next start.**

## How far did it get

Find the last thing that surely happened. The fault is right after it.

| Seen | It got to | Look at |
|---|---|---|
| Back at the maker's logo or menu at once | The bootloader refused the image | Image format, size, page size, addresses, signature or lock state, a missing hardware description. Compare its header with the original's: `scripts/kernel_facts.py` on both |
| Nothing, no log at all | Before or during unpacking | Load address, wrong or missing hardware description, wrong chip, a kernel larger than its place |
| A log that ends in the middle | A driver | The last line and the driver after it, by start-up order |
| `Kernel panic`, `Unable to handle kernel` | A driver | The function named at `PC is at` |
| `Unable to mount root fs`, `No working init found` | The kernel is fine | Ramdisk: missing, wrongly packed, 32-bit against 64-bit programs |
| The kernel runs, no Android | `init` | Mount table, names of partitions, a service it waits for, SELinux |
| Logo of Android, forever | Android's main process stops and starts again | Android's own log: the first crash, not the last |
| Home screen, then a restart | A watchdog, sleep, or heat | Does it happen with the cable in, and without? |

## Reading a kernel log

- **Read the first error, not the loudest.** Later ones usually follow from it.
- A driver that fails with `-ENODEV`, `-6` or `-121` didn't get an answer from its chip: wrong address, no power, held in reset. Compare pins and power with the original (`references/port/reading-a-kernel.md`), before touching the driver's code.
- "`regulator … not found`" or "`supply … not found`": the part asks for a voltage by a name this board doesn't have. It has no power, so everything behind it fails too.
- The new partition list must equal the original's. If not, stop all starts that could write.
- A time gap of seconds before the end: something waits for an answer that never comes.
- Normal and harmless on many devices: complaints about missing optional firmware, `deferred probe`, once.

Then change the one thing the log points to, and write down beforehand what the log should show if you are right.

## Reading Android's start

- `adb logcat -b all -d` right after the start, before the short log rolls over.
- **`cannot locate symbol "…"`, `library "…" not found`:** a closed driver file expects something this Android no longer has. Find which file, and give it a small library that answers. Never change the driver file first.
- **The same service starts every five seconds:** it crashes. Its first crash has the reason, in the log or in `/data/tombstones`.
- **`avc: denied`:** an access rule. For a trial, start permissive and see whether it goes further; then write the rule. "Goes further when permissive" is an answer, not a fix.
- **It hangs with no crash:** a service waits for another. `Waiting for service …` names it, often one that belonged to the phone the Android came from.

## A black screen that isn't dead

The computer sees it, the log goes on: only the picture is missing. Work backwards from the panel with the questions in `references/port/hardware-checks.md`, section Screen: light, bridge, panel, picture sent, picture transparent. Each can be answered without eyes.

## Faults that came up, and their causes

From the port of a 2014 tablet. All of them looked like "it doesn't work".

| Seen | Cause |
|---|---|
| Black, no log at all | The new kernel's serial port had no clock and stopped it at its first line |
| Black, log ends at the display | The panel's description claimed a control link; it was set up before the display's registers were there |
| Black, log complete, everything "works" | The first picture layer was fully transparent |
| Partition list 8 MB off | The sibling counts storage from another origin. Found before anything wrote |
| Android starts, no app can see its files | A loop in the kernel ended one copy early |
| Android's main process stops at start | A sensor library from Android 4 inside it |
| Hangs at start with SELinux on, fine without | One more service needed a rule, in one variant of the build only |
| Restarts seconds after the screen goes off, never on the cable | Storage lost power on the way into sleep |
| A restart hangs for good | A driver stuck while shutting down, and the watchdog was kept quiet |
