# Before saying no

"It isn't possible" is the last answer, never the first. Read this whenever you are about to tell the person that something can't be done, or that a route is closed.

- [Two kinds of no](#two-kinds-of-no)
- [The ladder](#the-ladder)
- [What sounds like a no and isn't](#what-sounds-like-a-no-and-isnt)
- [How to say it when it is one](#how-to-say-it-when-it-is-one)

## Two kinds of no

**A stop for safety or ownership is immediate.** A device that isn't theirs, a lock that keeps it with its owner, a write without any way back. No ladder, no search for a way around. Say it and stop.

**Everything else is a question of work.** "No system for this model", "no kernel source", "nobody did it", "the link is dead" describe what you found so far. They say how much work is left, not that there is no way.

## The ladder

Climb it from the top and take the first step that holds. Write each step into `2-research/decision.md` as **works**, **closed, because …**, or **not checked**. A "not checked" is never a reason for a no.

| # | Step | It holds when | Closed only when |
|---|---|---|---|
| 1 | A ready system for the exact model | A build matches board and hardware version | Every list in `references/research/what-exists.md` was looked up by model, code name **and** board name |
| 2 | The same hardware under another name | A rebadged model, or another brand from the same factory, has a build or firmware | Board name, factory's build machine and firmware project name were searched |
| 3 | A generic system image | It came with Android 9 or newer, and unlocks. With Android 8, or Treble by an update, it is worth a test | `ro.treble.enabled` isn't `true`, or the lock's own list is worked through |
| 4 | A port from a device with the same chip | A sibling runs something newer, with driver files | No relative of the chip has anything newer (`references/research/which-chip.md`) |
| 5 | A port from the chip maker's own kit | The chip's maker, or a maker of small computers with the chip, published one | The chip's page names none and a search found none |
| 6 | A newer Android on **this device's own kernel** | The kernel starts on it already, so screen and touch work. Only Android changes, by one to three versions as a rule | The kernel lacks what that Android needs and can't be extended |
| 7 | An own kernel, with drivers written from the maker's kernel file | A relative's kernel source exists, and this device's kernel file is at hand | No kernel image can be got from backup, firmware or archive, or no kernel source for any relative |
| 8 | Linux instead of Android | The chip runs on the standard kernel, and the person's use fits | They need Android apps, or the chip isn't covered |
| 9 | The present system, made pleasant | It starts and can be used | It doesn't start |
| 10 | One job in place of all | A clock, a picture frame, a music player, a camera, a second screen | The hardware is broken |

Steps 4 to 7 are explained in `references/choose/choosing-a-base.md`. They mix: a common result is Android from one place, driver files from another, and the kernel of a third with this device's parts.

Each step also needs what every write needs: an unlocked or open bootloader, and a way back (`references/protect/bootloader.md`, `references/protect/backup.md`). If one of them is missing, the step isn't closed yet either; the missing thing becomes the next task.

## What sounds like a no and isn't

| It sounds final | What it means |
|---|---|
| "The maker never published the kernel source" | A relative's source plus this device's kernel file can replace it. The kernel file names the chips, pins and values: `references/port/reading-a-kernel.md`. The port this skill comes from was made that way |
| "There is no LineageOS for it" | LineageOS never supported any older MediaTek, Rockchip, Allwinner or Unisoc device. For those the answer lies closer to the chip |
| "Its kernel is too old for Android 12" | On this kernel. A relative may have a newer one; if not, Android 11 is still years better than what it has |
| "The firmware link is dead" | Archives, other file names, the board name in quotes, the same factory's other brands, a second owner |
| "The driver files stop at Android 9" | Then Android 9 is the aim, not nothing |
| "The new kernel only shows black" | A fault with a cause. `references/port/failed-starts.md` |
| "It has only 1 GB of memory" | It limits the version, and it is a reason for the lighter build |
| "Nobody in the thread got the camera to work" | Ask the person whether they need the camera |
| "It can't be unlocked today" | Work through `references/protect/when-the-lock-is-closed.md`: a waiting time, a saved code, a page in an archive, or no lock at all. Until it opens, steps 9 and 10 are the offer |

## How to say it when it is one

A no from the bottom of the ladder has four parts:

1. **What was tried:** the steps, each with its reason, in their words.
2. **What it hangs on:** the one or two missing things, by name.
3. **What would change it,** and how they would notice: a kernel release, a firmware that turns up, a tool that learns the chip.
4. **What works today:** steps 9 and 10, as a real offer with a first action.

> I looked for a ready system, for the same tablet under other names, for relatives with the same chip and for the chip maker's own version. All four are closed: [one line each]. It hangs on one thing: nobody has published a kernel for this chip, and your tablet's own one can't be copied out while it is locked. If its maker ever offers an unlock, this starts again from your folder. What I can do today is make it a good reader: it needs 20 minutes and nothing on it is at risk. Shall I?

Write the same into `2-research/decision.md`, with the date. The next session, or the next owner of this model, starts there.
