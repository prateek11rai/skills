# Choosing what to build from

Read this when no ready system fits the device and a port is the next step: which kernel, which driver files and which Android to start from. Most failed ports fail here, not in the code.

- [Three choices, not one](#three-choices-not-one)
- [The closest to the chip wins](#the-closest-to-the-chip-wins)
- [The kernel](#the-kernel)
- [The driver files](#the-driver-files)
- [The Android](#the-android)
- [Comparing siblings](#comparing-siblings)
- [Keeping the device's own kernel](#keeping-the-devices-own-kernel)
- [Tempting and wrong](#tempting-and-wrong)
- [Write the decision down](#write-the-decision-down)

## Three choices, not one

A system for an old device has three parts, and they may come from three different places:

| Part | Must match | May differ |
|---|---|---|
| **Kernel** | The chip, or a relative from the same family | Brand, screen, touch, buttons: these get replaced |
| **Driver files** (closed: graphics, camera, radio, video) | The chip, the Android version, **and** the kernel version they were made for | The model |
| **Android** | The Android version of the driver files, 32 or 64 bit, and how the storage is divided | The chip, and the brand. Its drivers are taken out anyway |

Example: the kernel and driver files came from a phone with a relative of the chip, Android itself from the OnePlus One, which has another maker's chip altogether. It fitted because it was the same Android version, 32-bit, and kept drivers in the same place.

**The driver files set the version.** They can't be rewritten, so find them first, and take the kernel and the Android that fit them.

## The closest to the chip wins

A famous name on the system says nothing about how well it fits. What counts is how close the kernel and driver files are to this chip. Look in this order:

1. **A maintained community tree for the chip**, such as LineageOS's shared trees for Qualcomm, Exynos and Amlogic. Closest in practice, because hundreds of faults are fixed already.
2. **The chip maker's own release**: Qualcomm's at CodeLinaro, Rockchip's kernel, a kit from a maker of small computers with the same chip.
3. **A phone maker's kernel for a sibling**, plus the driver files of that sibling's newest firmware.
4. **One developer's port** for a sibling, with its sources.
5. **The standard Linux kernel**, where the chip is covered and open graphics exist.

Take a lower one when a higher one doesn't exist, is older than what the lower one offers, or lacks something the person needs. The chip's page in `references/research/chips/` says which of these exist.

When a ready system exists for the exact model, none of this is needed. LineageOS, GrapheneOS or a chip-near community build is then chosen by `references/choose/choosing-a-system.md`.

## The kernel

Ask in this order; an early no outweighs any number of later yeses.

1. **Same chip, or a proven relative?** Compare `/proc/cpuinfo` and the board platform, not the marketing name.
2. **Is the source public, whole, and does it build?** A kernel without its settings file or with missing parts costs weeks.
3. **Did it run the target Android** with working driver files? A kernel version alone promises nothing.
4. **Same helpers around the chip:** power chip, Wi-Fi and radio chip, sound chip. Each different one is a driver to bring.
5. **Same way of describing the hardware:** both with a device tree, or both without.
6. **History:** single changes with reasons can be followed. One huge upload can't.

Screen, touch, sensors and cameras will differ in any case. Don't choose by them, but count them: each is a day or a week. Whether their drivers are already in the candidate's kernel can be checked in a minute, with the chip names from the device report.

## The driver files

- They are a set. Take all graphics files from one source, all camera files from one source.
- They were made for one Android version, and often for one kernel version. One Android version up can often be bridged with small libraries, two rarely.
- The newest firmware of **any** device with the chip may hold newer files than this model ever got: look at siblings sold a year later.
- 32-bit files need a 32-bit Android, also on a 64-bit chip.

## The Android

Take a finished official build of the version that the driver files need, for a device with the same processor type and storage layout. LineageOS is the usual choice here for a practical reason: signed old builds for hundreds of devices can still be found. It is a source of parts, not a recommendation of a brand.

## Comparing siblings

Put every candidate into one table, with evidence, and decide by the first row in which they differ:

| | Candidate A | Candidate B |
|---|---|---|
| Chip the same, or a relative? | | |
| Kernel source: public, whole, builds? | | |
| Newest Android with **working** graphics, sound, Wi-Fi | | |
| Driver files for that Android: where? | | |
| Storage divided the same way? 32 or 64 bit? | | |
| Helpers the same: power, Wi-Fi, sound? | | |
| How many parts of ours does its kernel know already? | | |
| Last change, and does the author answer? | | |
| What its users say is broken | | |

Three rules for close calls:

- **Say why each other one lost,** in a line each. The person will meet its name again in a forum.
- **What works beats what is new.** A sibling with a complete Android 8.1 beats one with an Android 11 without graphics.
- **The same chip beats the same name.** "Tab 7 2015" and "Tab 7 2016" may share nothing but the box.
- **Two half-siblings can make a whole one:** the kernel from one, driver files from the other, if both fit the same kernel version.

## Keeping the device's own kernel

Often forgotten, and sometimes the shortest way. The maker's kernel already runs this screen, touch and radio perfectly. Put a newer Android on top of it when

- no sibling has kernel source, or bringing up another kernel isn't worth it to the person;
- the kernel has what that Android asks for: `python3 scripts/kernel_facts.py boot.img` lists the settings it lacks, if the kernel carries them;
- driver files exist that work with this kernel version: the device's own, or a sibling's with the same kernel version.

A device that came with Android 9 or newer is built for exactly this: a generic system image on the maker's kernel and drivers. On older ones expect one to three Android versions, small libraries between old driver files and new Android, and no fixes for the kernel. Say that last part to the person.

## Tempting and wrong

| Tempting | Why not |
|---|---|
| The newest Android in the list | Its driver files may not exist for this chip |
| The most famous system | It may never have seen this chip family |
| The sibling from the same brand | Brands change chip makers between two models |
| The kernel with the higher number | Without driver files made for it there is no screen |
| Building Android from source first | It answers no open question, needs hundreds of gigabytes and costs days. A finished build does the same job; `references/port/porting.md` says what is compiled and what isn't |
| Installing the sibling's system "just to see" | Its kernel carries the sibling's voltages and pins |

## Write the decision down

Fill in `2-research/decision.md` (made with the folder): what was chosen for each of the three parts, the runner-up, why it lost, what is still unproven, and the first cheap test that would prove the choice wrong. Do that test first.
