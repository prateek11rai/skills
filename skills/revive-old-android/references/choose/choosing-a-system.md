# Choosing a system and an Android version

Read this at stage 6, with the device report and the research. There is no favourite system and no favourite version here: the device decides. Facts checked on 2026-12-30.

- [The rule](#the-rule)
- [Step 1: how new can it be](#step-1-how-new-can-it-be)
- [Why the kernel decides](#why-the-kernel-decides)
- [Step 2: which systems exist](#step-2-which-systems-exist)
- [Step 3: weigh them](#step-3-weigh-them)
- [For everyday use](#for-everyday-use)
- [Raising the limit with a newer kernel](#raising-the-limit-with-a-newer-kernel)
- [Why the example ended at Android 8.1](#why-the-example-ended-at-android-81)
- [Don't recommend](#dont-recommend)

## The rule

Recommend **the newest version that is proven to work fully on this device, or on a sibling with the same chip, and that the person's apps and the memory can live with.** Look from the newest down. Never carry the version from another job over to this one.

A device from 2019 can often run this year's Android. A device from 2014 usually can't, and the reasons can be named. Name them to the person.

## Step 1: how new can it be

```sh
python3 scripts/ceiling.py --report DEVICE_FOLDER/1-original/report/summary.json
```

It gives an upper limit from three facts, and says which one sets it.

| Kernel of the device or its sibling | Newest Android LineageOS officially reached | Devices counted |
|---|---|---|
| 3.0 | 7.1 | 21 |
| 3.4 | 11 | 112 |
| 3.10 | 11 | 90 |
| 3.18 | 11 | 28 |
| 4.4 | 15 | 64 |
| 4.9 | 15 | 96 |
| 4.14 and newer | 17 | 403 |

Counted from the 814 device pages in LineageOS's wiki. "Reached" is the best device in each row, not a promise for yours; many stopped earlier. The chip's own page (`references/research/chips/`) is closer to the truth, and a proven build closer still.

| Memory | Google's least for a new phone with that version |
|---|---|
| 512 MB | Android 8.1 to 10 |
| 1 GB | Android 11 and 12 |
| 2 GB | Android 13 |

These are the least, not comfort. Google published no number of this kind for later versions; press reports name 2 to 4 GB. The legal floor in Google's compatibility rules is lower still and no guide to comfort. A processor that is 32-bit only ends at Android 15, because Android 16 needs a 64-bit kernel. Some cheap phones have a 64-bit processor with 32-bit software; the report's `kernel_bits` tells.

## Why the kernel decides

Android 12 moved its network rules into a kernel technique called eBPF and dropped the older way. Kernels up to 3.18 don't have it, and nobody has brought a complete version back to them, so devices on those kernels end at Android 11. On 4.4 and 4.9 LineageOS did bring it back, and accepts those devices up to Android 15 only. Android's own network loader refuses kernels below 4.9 from Android 12, below 4.14 from 14, below 4.19 from 15, and below 5.4 from 16.

Say it like this:

> Your device's inner software (the kernel) is from 2014. Newer Androids need parts that it doesn't have. The newest version that anyone got running well on this chip is Android 11, so that is where I look first.

## Step 2: which systems exist

Look the code name up in each project's own list. All of these are free. `curl` works the same on macOS, Linux and Windows; on Windows write `curl.exe`.

```sh
curl -fsSL https://raw.githubusercontent.com/LineageOS/lineage_wiki/main/_data/devices/CODENAME.yml
```

That file names the chip, the kernel, every version the device ever had, and whether anyone looks after it. "Not found" means LineageOS never supported it. Whether it is built today is in another list:

```sh
curl -fsSL https://raw.githubusercontent.com/LineageOS/hudson/main/lineage-build-targets
```

| System | For which devices | Where to look | Know this |
|---|---|---|---|
| **LineageOS** | The widest range: 814 devices ever, 383 built today | The two addresses above | No Google apps included. The first place to look |
| **GrapheneOS** | Google Pixel only: 6a, 7, 8, 9, 10 families, Fold, Tablet. The 11 family is experimental; 6 and 6 Pro are past their end | grapheneos.org/faq | The strongest security. Nothing for older or other devices |
| **CalyxOS** | Pixel 6 to 10a, Fairphone, some Motorola, SHIFTphone | calyxos.org/docs/guide/device-support | Replaces Google's services. Some devices get no firmware fixes any more |
| **/e/OS** | About 250, back to 2016 | doc.e.foundation/devices | "Community" builds get less care than official ones |
| **iodéOS** | About 60 | iode.tech | Check which Android version each device is on |
| **crDroid**, **Evolution X**, **PixelOS** | Popular phones, 100 to 150 each | crdroid.net, evolution-x.org, pixelos.net | One volunteer for each device. Look at the date of the last build |
| **LineageOS for microG** | As LineageOS, and keeps the last build of dropped devices | lineage.microg.org | A build round takes weeks |
| **Unofficial LineageOS** | Old and rare devices | XDA, 4PDA, GitHub, `references/research/what-exists.md` | The main hope for devices from before 2016. Judge the author and the thread |
| **Generic system image** | Devices that came with Android 9 or newer. With 8, or updated to 9: worth a test | TrebleDroid's wiki list | Second to a system made for the exact device, ahead of any port: `references/choose/routes.md` |
| **Nura** (postmarketOS until September 2026) | About 190, some from 2009 to 2015 | nura.eco/install | Linux, not Android: no Android apps by itself. The project says it isn't ready for everyone |
| **Ubuntu Touch** | About 110 | devices.ubuntu-touch.io | Linux with its own apps |
| **Sailfish OS** | Some Sony Xperia, Jolla | docs.sailfishos.org | Partly closed, paid licence for some features |

Also look for ports made with this skill, `references/finish/repositories.md` says how: someone may have done exactly this device.

## Step 3: weigh them

| Question | Weigh |
|---|---|
| Does it match this exact model and board? | No match, no install |
| When was the last build, and does the maintainer still answer? | A build from this year beats a newer Android from a dead project |
| Does everything the person needs work: calls, camera, Wi-Fi? | A fully working Android 11 beats an Android 14 without a camera |
| Which Android do their apps need? | Look up the lowest version each app accepts today |
| Does it get security updates? | Matters for a phone with a bank app, hardly for an offline reader |
| How much memory is there? | With 1 GB prefer the lighter, older version |

**No project is the default.** GrapheneOS is the best answer for a Pixel it supports and no answer for anything else. LineageOS is the best answer where someone looks after the device today, and never supported the older MediaTek, Rockchip, Allwinner and Unisoc chips. There a build close to the chip, from its maker's kit or a developer who knows it, is the better one. Judge by the table, then by the name.

**Bank and payment apps** ask Google whether the system is certified, and an unlocked device with a custom system usually isn't. A GrapheneOS device with its bootloader locked again does best, and some bank apps still refuse. If such an app is a must, look up that app before recommending any change, and say that nobody can promise it.

**A must that no system meets,** such as contactless payment: say so in the first sentence, and recommend the maker's own system as long as it still gets updates. No change is a full answer. Name the custom system that comes closest, for the day the maker's updates end or the must goes away.

**Google's store on a system built by hand** may refuse with "device isn't certified". Google has a page where owners register their own device after signing in, google.com/android/uncertified. What it asks for at the moment is only visible there. It opens the store, not the bank apps. Without Google's apps, F-Droid and Aurora Store are the usual ways.

Offer one, with the reason, and name the second best. If a project says a device's bootloader can be locked again with its system, that is worth having; never lock it again otherwise, because a locked bootloader with a foreign system can leave the device unable to start.

## For everyday use

Whoever wants "a normal phone" needs four things to go on working: the app shop, a browser, the messenger and the bank. Their lowest Android moves up every year, so look each up on its maker's own help page before you call a version good enough. As found in December 2026:

| App | Lowest Android |
|---|---|
| Chrome | 10 |
| Firefox | 8 |
| Google Play | Press reports of July 2026 say that support for Android 6 ends; check it for the version at hand |
| Messenger, bank | Differs for each one: ask which they use, then look it up |

Two more things to say before they decide:

- **Google's apps usually aren't in a volunteer system.** They are added in a step of their own, right after the installation, and the shop may still call the device "not certified". Google's page for registering it is named above.
- **Calls and mobile data are the parts that volunteer builds miss most often.** "Phone works" in a build's list can mean 2G and 3G only. Ask which operator they have, and look for a report of VoLTE on this exact model.

## Raising the limit with a newer kernel

If the kernel is what sets the limit, look for a newer one before settling:

1. **A sibling's.** The same chip was often sold later with a newer kernel. The Snapdragon 660 came with 4.4 and LineageOS now keeps a shared 4.19 kernel for it, which lifts its limit from Android 15 to the newest.
2. **LineageOS's shared kernels**, one for each chip, listed in its Changelog 32: Snapdragon 660, 845, 855, 865, 888 and newer, MSM8953, MSM8996 and MSM8998, and Amlogic's.
3. **Mainline Linux.** Volunteers brought some old chips to today's Linux. That mostly helps Nura, because Android's closed driver files for graphics, camera and radio expect the maker's kernel.

Then ask `ceiling.py` again with `--kernel` and that version. Moving a device to another kernel is a port (`references/port/porting.md`): the screen, touch, charging and cameras must be carried over. Recommend it when three things are there: the sibling's kernel is public, it runs the newer Android with working driver files, and the person wants the time spent. For chips whose driver files stop at an old Android, a newer kernel alone gains nothing.

## Why the example ended at Android 8.1

Not because 8.1 is a good default. For that tablet (`references/port/worked-example.md`):

| Fact | Effect |
|---|---|
| Chip MT8312, a relative of MT6582, on 3.4 and 3.10 kernels | Android 11 at the very most |
| No system existed for the model, and none newer was found for its siblings | It had to be a port from what a sibling had |
| The newest complete set of driver files for that chip was made for Android 8.1 | **This set the version.** Without driver files there is no screen, no Wi-Fi, no radio |
| 1 GB of memory | 8.1 is fine; newer gets tight |
| The reading app's add-ons need Android 8 | 8.1 is enough |

Another device gives other answers in the same table. Fill it in for each one and put it into `2-research/hardware.md`.

## Don't recommend

DivestOS ended in December 2024, PixelExperience in April 2024, and ArrowOS makes no builds any more. Replicant still exists, but on Android 6. Old downloads of these may work and get no fixes. BlissOS and Android-x86, for Intel tablets, currently offer only old images.
