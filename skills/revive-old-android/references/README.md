# Map of the references

Every page, and when to open it. Open one when its line fits what is in front of you, not before. Every path is written from the skill's folder, here and on every page.

`SKILL.md` names the first page for each stage. This map has the rest.

## start: the person, the computer, the cable

| Page | Read when |
|---|---|
| `references/start/talking-to-the-person.md` | At the very beginning, and before every warning or bad news |
| `references/start/computer-setup.md` | adb is missing, or USB makes trouble on the computer's side |
| `references/start/tools.md` | The person asks what will be installed, or something besides adb is needed |
| `references/start/usb-debugging.md` | The device has to be made to answer |
| `references/start/reading-the-device.md` | The device answers |
| `references/start/when-it-doesnt-start.md` | The person's device shows black, a menu, or an endless logo, before any work of yours |

## research: what exists

| Page | Read when |
|---|---|
| `references/research/what-exists.md` | The device report is done |
| `references/research/which-chip.md` | You need the chip's family, or are about to use a service mode |
| `references/research/chips/mediatek.md` | MT65xx, MT67xx, MT81xx, MT83xx, Helio, Dimensity |
| `references/research/chips/qualcomm.md` | Snapdragon: MSM, APQ, SDM, SM |
| `references/research/chips/samsung.md` | Any Samsung device; Exynos chips |
| `references/research/chips/unisoc.md` | Unisoc and Spreadtrum: SC, SP, T-series |
| `references/research/chips/allwinner.md` | Allwinner: A10 to A64, H-series |
| `references/research/chips/rockchip.md` | Rockchip: RK |
| `references/research/chips/others.md` | Amlogic, Tegra, Kirin, OMAP, Intel Atom, Marvell |

## choose: the decision

| Page | Read when |
|---|---|
| `references/choose/routes.md` | The research is done |
| `references/choose/choosing-a-system.md` | More than one system or Android version comes into question, or somebody asks "how new" |
| `references/choose/choosing-a-base.md` | No ready system fits: which kernel, driver files and Android to build from |
| `references/choose/before-saying-no.md` | You are about to say that something isn't possible |

## protect: the copy, the lock, the writing

| Page | Read when |
|---|---|
| `references/protect/backup.md` | Before the first write, and when a copy is incomplete |
| `references/protect/bootloader.md` | The lock comes into question |
| `references/protect/weighing-an-unofficial-way.md` | An unlock tool that isn't the maker's comes up, or every official way is closed |
| `references/protect/when-the-lock-is-closed.md` | The maker's unlock is gone, refused or unknown, or you are about to say "it can't be unlocked" |
| `references/protect/installing-safely.md` | Before every write, and when the person brings a file |

## port: building what nobody built

| Page | Read when |
|---|---|
| `references/port/porting.md` | A port was chosen |
| `references/port/starting-the-repositories.md` | The first day of a port: where the work goes, names, starter files with a test bed |
| `references/port/reading-a-kernel.md` | There is no source for this device, or a value has to be compared with the original |
| `references/port/build-environment.md` | A kernel or a small library has to be compiled (Android itself never is) |
| `references/port/hardware-checks.md` | A part of the hardware has to be compared or brought to work |
| `references/port/failed-starts.md` | A trial start failed |
| `references/port/worked-example.md` | You want to see how all of it went once, start to end |

## finish: testing, trimming, sharing

| Page | Read when |
|---|---|
| `references/finish/test-bed.md` | A new system runs |
| `references/finish/off-empty-and-charging.md` | A new system runs and wasn't yet charged from the wall, or run empty; the start-up or charging pictures should change; it charges here but not there |
| `references/finish/small-build.md` | Everything works and the person wants less |
| `references/finish/repositories.md` | Looking for others' ports, or publishing one |
| `references/finish/sharing.md` | The person wants to give it to others |

## Adding a page

1. **One question, one page.** If the answer fits into ten lines, it goes into the page that already covers the subject. If a page passes 200 lines, split it by question.
2. **Pick the folder by the moment it is needed,** not by the subject. A new folder needs three pages.
3. **Name it after what the reader wants,** in small letters: `reading-a-kernel.md`.
4. **Add one line to this map,** and say when to read it, not what is in it.
5. **Name it in `SKILL.md` only** when every run of a stage needs it.
6. **Say each thing once.** Point to the other page by its full path.
