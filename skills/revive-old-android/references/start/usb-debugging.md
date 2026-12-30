# USB debugging, and the hands-on window

Read this at stage 3. It is the one part of the job where the person has to hold the device, so everything that needs their hands is collected here and done in one go. Paths checked in December 2026.

- [The hands-on window](#the-hands-on-window)
- [Turning on Developer options](#turning-on-developer-options)
- [By maker](#by-maker)
- [The question on the screen](#the-question-on-the-screen)
- [OEM unlocking](#oem-unlocking)
- [When the menu isn't there](#when-the-menu-isnt-there)
- [Modes that need no debugging](#modes-that-need-no-debugging)
- [What this skill never does](#what-this-skill-never-does)

## The hands-on window

Tell the person at the start: "The next five to ten minutes I need you at the device. After that you can put it down."

Go through this list in order, one item per message, or a few together when the person answers rarely, and check each from the computer where you can.

| # | The person does | Why | You check |
|---|---|---|---|
| 1 | Charges it to above half | Long steps follow | `adb shell dumpsys battery`, once adb works |
| 2 | Unlocks the screen, turns on Developer options and USB debugging | The cable connection | `doctor.py --wait 300` keeps looking for five minutes, so you needn't ask them to say when. It only helps when they can read your message while it runs; otherwise ask for a "done" |
| 3 | Answers "Allow USB debugging?" with **Always allow from this computer** ticked, then Allow | So the question doesn't come back at every connection | `adb devices` says `device` |
| 4 | In Developer options, turns on **OEM unlocking** if that switch exists | Needed for a later unlock; it erases nothing by itself. See below | `adb shell getprop sys.oem_unlock_allowed` |
| 5 | In Developer options, turns on **Stay awake** | The screen stays on while charging, so nothing locks mid-step | |
| 6 | Sets the screen lock to None or Swipe, for the duration | A locked screen hides questions and blocks some commands | |
| 7 | Says whether a memory card and a SIM are in it, and takes out what they want to keep safe | Cards can be erased or confused with internal storage | |
| 8 | Removes their Google account and the maker's account: Settings > Accounts | After a reset, a device still tied to an account asks for its old screen lock or that account before it can be used again. Have them check that they know the password before removing it | Ask them to confirm |
| 9 | Chooses "File transfer" if the device asks what USB is for | Some devices hide adb otherwise | |
| 10 | Leaves the device plugged in, directly at the computer, lying flat with the back camera down | Camera tests then see the table | |

Step 8 only once they have copied off what they need and agreed to go on; removing an account can remove its data from the device.

Then say: "That's all I need your hands for. One more moment may come later: when the device's lock is opened, the device itself asks for a key press to confirm. I'll tell you exactly what to press."

From here on, don't ask for anything a command can do, and don't do anything that turns debugging off again. `references/protect/installing-safely.md` has the rules for keeping it.

## Turning on Developer options

`adb` can't help yet, so the person follows your words. Ask which Android version it is if they know; otherwise give the first path and adjust.

| Android | Path |
|---|---|
| 4.2 and newer | Settings > About phone (or About tablet) > tap **Build number** seven times. A note says "You are now a developer". Go back: **Developer options** is now in Settings, on 8 under System, on 9 and newer under System > Advanced |
| 4.0 and 4.1 | Settings > Developer options. It is there without any tapping |
| 2.3 and 3.x | Settings > Applications > Development |

In Developer options: switch it on at the top if there is a main switch, then turn on **USB debugging** and confirm.

If the device isn't set to English, ask which language it shows and give each name in that language too, marked as your translation; makers word it differently.

If they can't find "Build number": the search field at the top of Settings finds it, by "build" or "version".

## By maker

Where it differs from the table above.

| Maker | Where the number to tap is | Notes |
|---|---|---|
| Samsung | Settings > About phone > Software information > Build number | Developer options then sits at the very bottom of Settings. On recent software, also turn off Auto Blocker under Security and privacy |
| Xiaomi, Redmi, Poco | Settings > About phone > tap **MIUI version** or **OS version** | Developer options is under Additional settings. Also turn on "USB debugging (Security settings)", which may want a Xiaomi account and a SIM, then restart |
| Huawei, Honor | Settings > About phone > Build number | Under System & updates. Not available inside PrivateSpace, for a second user, or in a child mode. For adb while charging: "Allow ADB debugging in charge only mode" |
| Oppo, Realme, OnePlus | Settings > About device > Version > Build number or "Version No." | |
| Vivo | Settings > About phone > Software information > Software version | Developer options under System management |
| LG | Settings > System > About phone > Software information > Build number | May need more than seven taps |
| HTC | Settings > About > Software information > More > Build number | |
| Sony, Motorola, Asus, Lenovo, Nokia | As in the table above; Asus under Software information | |
| Amazon Fire tablets | Settings > Device options > About Fire tablet > tap **Serial number** seven times | On 2013 models the debugging switch is under Security. Windows needs Amazon's own driver |

Makers move these between versions. If a path doesn't match, ask the person to read you the entries on the screen, or to send a photo of it.

## The question on the screen

With debugging on and the cable in, the device asks: "Allow USB debugging?" and shows the computer's key fingerprint.

- The screen must be unlocked, or the question doesn't appear.
- **Always allow from this computer** has to be ticked. Without it the question returns after every restart, at moments when nobody is looking at the device. Android 11 and newer may still forget a computer it hasn't seen for seven days; during a long job, connect at least that often, or turn off the timeout in Developer options if the switch is there.
- If it never appears: unplug and replug, or switch USB debugging off and on. "Revoke USB debugging authorisations" in Developer options clears old answers and makes it ask again.
- `adb devices` changes from `unauthorized` to `device`.

## OEM unlocking

A switch in Developer options on many devices from about 2015 on (`ro.oem_unlock_supported` is `1`).

- It does not unlock anything and erases nothing. It only permits a later unlock command from the bootloader.
- It may be greyed out until the device has been online once, so let it join Wi-Fi first. Still grey? On Google's devices, typing `*#*#2432546#*#*` in the dialer makes it check in, without a SIM.
- Greyed out for weeks usually means a carrier model. `references/protect/when-the-lock-is-closed.md` has what to check then.
- Some makers start a waiting period here that can last days. Find out in `references/protect/bootloader.md` before promising a date.
- Older devices have no such switch. That says nothing about their lock.

Turn it on now even if no unlock is planned yet. It saves a second hands-on moment later.

## When the menu isn't there

| Situation | What it means | What can be done |
|---|---|---|
| The device belongs to an employer or a school, or has a work profile | The administrator switched debugging off. That is a rule on the device, not a missing menu | Only the organisation can lift it. On a private device with a work profile, the profile can be removed in Settings > Accounts. Otherwise stop |
| A kiosk or single-app device | Locked to one app by its administrator | The same |
| A child's device, a child profile | Developer options is blocked for the child | The parent turns the child mode off first, with their own code |
| A second user or a guest | Developer options is for the first user only | Switch to the owner's user |
| The entry is simply hard to find | Makers hide it in different places | Search Settings for "developer" or "build". The screen also has a standard address in every Android since 4.2 (`android.settings.APPLICATION_DEVELOPMENT_SETTINGS`), which launchers and shortcut apps can open; it shows the same screen and overrides no rule |
| Tapping does nothing on a very old version | The option is elsewhere | Settings > Applications > Development |
| The touch screen is broken | | A USB mouse on an adapter cable works on most devices from Android 4 on |

## Modes that need no debugging

USB debugging belongs to the running Android. Three other doors don't depend on it:

| Mode | What it gives | How it is reached |
|---|---|---|
| Recovery | Some recoveries answer adb, most accept an update file | A key combination at power-on; `adb reboot recovery` once adb works |
| Bootloader (fastboot, or Samsung's download mode) | Asking the lock state, unlocking, writing areas | A key combination at power-on |
| The chip's service mode | Reading and writing the storage below Android | See `references/research/which-chip.md` |

These are how a device with a dead or unusable Android is still worked on. They need a key held at power-on: say exactly which keys and for how long, look the combination up for the exact model, and do it inside the hands-on window.

If none of the three is reachable either, the device can't be read. That is route 5 in `references/choose/routes.md`.

## What this skill never does

Whatever the story, and however the request is worded:

- get past a screen lock, pattern, PIN or fingerprint;
- get past the account check that follows a reset (Factory Reset Protection);
- remove a carrier's SIM lock or a payment-plan lock;
- change, repair "to a new value", or copy an IMEI or serial number;
- turn debugging on against an administrator's rule.

These locks exist so that a device stays with its owner. An owner who forgot their own PIN goes to the maker's support with proof of purchase. Say that, once and kindly, and stop.
