# The bootloader: is it open, and can it be opened

Read this at stage 5, to know what is possible, and again at stage 9, before unlocking. Makers' policies as checked in December 2026; they change, so read the maker's own page on the day.

- [What it is, for the person](#what-it-is-for-the-person)
- [Reading the lock](#reading-the-lock)
- [What each maker allows](#what-each-maker-allows)
- [The unlock itself](#the-unlock-itself)
- [What unlocking costs](#what-unlocking-costs)
- [When it can't be unlocked](#when-it-cant-be-unlocked)

## What it is, for the person

> The first small program that runs when you press the power key decides what is allowed to start. On most devices it only starts the maker's own Android: it is "locked". To start anything else, that lock has to be opened once. The maker makes that deliberate: it erases the device, and the device asks you to confirm with a key press.

Many devices from before 2015, and most no-name ones, have no such lock at all.

## Reading the lock

| Where | How | Says |
|---|---|---|
| In Android | `getprop ro.boot.verifiedbootstate`: `green` or `yellow` is locked, `orange` unlocked. `getprop ro.boot.flash.locked`: `1` locked, `0` unlocked | Only on devices from about 2015 on. Missing properties say nothing |
| In Android | `getprop ro.oem_unlock_supported`, `getprop sys.oem_unlock_allowed` | Whether the "OEM unlocking" switch exists and is on |
| In the bootloader | `fastboot getvar unlocked`, `fastboot flashing get_unlock_ability` (`1`: an unlock would be accepted) | The answer that counts. Reach it with `adb reboot bootloader`, leave with `fastboot reboot` |
| In the bootloader, older devices | `fastboot getvar all`, `fastboot oem device-info` | Not standard commands: each maker has its own words, or none; read all of it |
| Samsung | The download mode screen names the lock and the Knox state | Samsung has no fastboot |
| Sony | The service menu shows "Bootloader unlock allowed: Yes" or "No" | "No" is final for that unit |
| MediaTek no-name devices | The chip's service mode reports whether secure boot is on at all | See `references/research/which-chip.md` |

Only read at this point. `getvar` and `get_unlock_ability` change nothing.

A device that sits in its bootloader and won't leave it: `references/start/when-it-doesnt-start.md`.

An old bootloader can be odd: few commands, an unusual USB number, trouble with the standard `fastboot` tool. Try queries before anything else, and note what it knows.

## What each maker allows

Only official ways, as of December 2026. "Yes" means the maker offers a way today for at least some models. Read on the maker's own pages: Google, Sony, LG, HTC, Lenovo, Fairphone. The other rows rest on LineageOS's pages, the community list below and press reports, because the maker says nothing or its page couldn't be opened. Check those again before telling the person yes or no.

| Maker | Today | How | Waiting, accounts |
|---|---|---|---|
| Google Nexus, Pixel | Yes, except units locked to a carrier | OEM unlocking switch, then `fastboot flashing unlock` (Nexus before 2015: `fastboot oem unlock`), confirm on the device | The switch needs one moment online |
| Samsung | Depends. Older international models: yes. Models sold by US carriers: no. Reports say software from One UI 8 on no longer has the switch | OEM unlocking switch, then download mode and "Device unlock mode" | Must be online |
| Xiaomi, Redmi, Poco | Depends on region and software | Bind the device to a Xiaomi account in Developer options > Mi Unlock status, then Xiaomi's Mi Unlock program on Windows | Days of waiting, an account of some age, a SIM, and a limit of devices per year. Stricter under HyperOS and in China |
| Huawei, Honor | No. Huawei stopped giving out codes in 2018 | | |
| Sony Xperia | Depends on model and carrier | A code from Sony's developer site for the IMEI, then `fastboot oem unlock CODE` | |
| Motorola | Depends on model and carrier | A code from Motorola's site, with a Motorola account | Some newer models must be online for days first; for one of 2026 the press reports a seven-day wait and no code at all |
| LG | No. LG's developer service ended on 31 December 2021 | | |
| HTC | Not from 2027 on. HTC says its unlock site ends on 31 December 2026 | A code fetched before that date belongs to one device; look for a saved one | |
| OnePlus | Depends. Global models: `fastboot oem unlock` after the switch. China: an application. Press reports for newer software name an ID check, days of review and a yearly limit | | |
| Asus | No. The unlock program's servers have been offline since 2023 | | |
| Lenovo | Depends on model | An application on Lenovo's site with IMEI and serial number | Account, yearly limit |
| Nokia (HMD) | No, for most models | | |
| Oppo, Realme, Vivo | Mostly no. Realme has an application app for some models | | Quotas |
| Amazon Fire | No official way | | |
| Fairphone | Yes | A switch in Developer options, which checks online; on older software a code from Fairphone's site | Online once |
| No-name devices with MediaTek or Allwinner chips | Usually yes, or there is no lock | `fastboot flashing unlock`, older: `fastboot oem unlock` | |
| No-name devices with Unisoc chips | Usually no | | |

LineageOS's install page for a device names the exact steps for that model, and is the better instruction whenever one exists. The community list at github.com/zenfyrdev/bootloader-unlock-wall-of-shame tracks policies per brand; use it for the policy facts only.

A maker that needs an account, a waiting period or a Windows program means the person has to act: creating the account and logging in is theirs to do, on their device and in their browser. Find this out at stage 5 and tell them the real timeline.

## The unlock itself

Before:

- The backup is made, checked, sealed and copied a second time. The unlock erases everything, and after it the old system's data can't be read any more.
- The person removed their accounts and heard, once more, that everything on the device is erased now.
- The battery is above 60 %.
- You know what you will start right after the unlock, and it is ready on the computer.

Then:

1. `adb reboot bootloader`.
2. The unlock command for this maker.
3. The device shows a question. **This is the one press that can't be done over the cable**: the person chooses "unlock" with the volume keys and confirms with the power key. Tell them exactly which keys, before the screen appears: on standard devices "Don't unlock" is selected first, and after 30 seconds without a key the question goes away and the command fails. Nothing is lost then; send it again.
4. The device erases itself.

After:

- **Don't let the maker's Android start and run its set-up.** Debugging would be off again and the person would be needed. Go from the bootloader straight to what you prepared: a recovery or rescue system with adb, by starting it from memory (`fastboot boot`) where the bootloader allows that, or by writing it to the recovery slot and starting that.
- If the maker's Android does start, the hands-on window has to be repeated: skip through set-up without accounts, Developer options, USB debugging, the OEM unlocking switch, which must still be on.
- Read the lock state again and log the result.

From now on the device shows a warning at every start that its software can't be checked. That is normal; tell the person, so it doesn't frighten them.

## What unlocking costs

Say these before, not after:

| Cost | For whom |
|---|---|
| Everything on the device is erased | Everyone |
| A warning screen at every start | Devices from about 2015 on |
| The warranty may end | Most makers say so, Fairphone doesn't in general; for an old device it has ended anyway |
| Samsung's Knox bit is set for good when a kernel starts that isn't Samsung's. Secure Folder and Samsung's payment service don't work on that unit any more, also after going back | Samsung |
| Sony removes keys that some camera and video features need, on models before 2017 for good; it may charge for repairs, and sends no more updates | Sony |
| Some banking, payment and streaming apps refuse to run on an unlocked device | Everyone, depending on the app |
| The maker's own updates stop | Rarely matters for an old device |
| A thief could install anything on a lost, unlocked device | Everyone. It is the trade for being allowed to do so oneself |

## When it can't be unlocked

- Check the chip's service mode (`references/research/which-chip.md`). Old MediaTek devices often have no secure boot, and then there is no lock to open.
- If the maker offers nothing and the chip has no open mode: the device keeps its maker's Android. Route 5 in `references/choose/routes.md` makes the best of it.
- **Which of the two holds?** An open service mode counts when the device answers it openly by itself: then nothing was closed. When the maker refused the unlock in writing, or the mode asks for signed files, the lock is closed on purpose. Stop there.
- Don't go looking for ways around a lock that the maker closed on purpose, and don't pay code-selling sites. Say plainly that this maker doesn't allow it for this model.
