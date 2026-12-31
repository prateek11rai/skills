# USB debugging, and when the person is needed

Read this at stage 3. It is the one part of the job where the person has to hold the device, so everything that needs their hands is collected here and done in one go. Paths checked in December 2026.

- [Two short moments](#two-short-moments)
- [Which phone, which Android](#which-phone-which-android)
- [Turning on Developer options](#turning-on-developer-options)
- [By maker](#by-maker)
- [The question on the screen](#the-question-on-the-screen)
- [OEM unlocking](#oem-unlocking)
- [When the menu isn't there](#when-the-menu-isnt-there)
- [Modes that need no debugging](#modes-that-need-no-debugging)
- [What this skill never does](#what-this-skill-never-does)

## Two short moments

The person is needed at the device twice: now, so that you can look, and once more after they decided for a new system. Don't ask now for what only the second needs. Many people stop after the look, and a long list makes a look feel like the start of an operation.

**Now, to look.** Say: "I need you at the device for about five minutes. After that you can put it down." One item in a message, and check each from the computer.

| # | The person does | You check |
|---|---|---|
| 1 | Opens "About phone" and reads you the model and the Android version | You know which of the paths below is theirs |
| 2 | Turns on Developer options, and in it **USB debugging** | `doctor.py --wait 300` keeps looking for five minutes, so nobody has to say when. It only helps when they can read your message while it runs; otherwise ask for a "done" |
| 3 | Unplugs the cable and plugs it back in, watching both screens | |
| 4 | Allows the connection on the computer if it asks, then on the device, with **Always allow from this computer** ticked | `adb devices` says `device` |

Then: "That's all for now. I only read from here on."

**After their yes to a new system.** Announce it as the second and longer moment, and say why:

| # | The person does | Why |
|---|---|---|
| 1 | Charges it to above half | Long steps follow. `adb shell dumpsys battery` tells |
| 2 | In Developer options, turns on **OEM unlocking** if that switch exists | Needed for the unlock; it erases nothing by itself. See below |
| 3 | In Developer options, turns on **Stay awake** | The screen stays on while charging, so nothing locks mid-step |
| 4 | Sets the screen lock to None or Swipe, for the duration | A locked screen hides questions and blocks some commands |
| 5 | Takes out a memory card and a SIM they want to keep safe | Cards can be erased or confused with internal storage |
| 6 | Copies off what they need, then removes their Google account and the maker's account: Settings > Accounts | After a reset, a device still tied to an account asks for its old screen lock or that account. They check first that they know the password. Removing an account can remove its data from the device |
| 7 | Leaves the device plugged in, directly at the computer, lying flat with the back camera down | Camera tests then see the table |

Then say: "That's all I need your hands for. One more moment may come later: when the device's lock is opened, the device itself asks for a key press to confirm. I'll tell you exactly what to press."

From here on, don't ask for anything a command can do, and don't do anything that turns debugging off again. `references/protect/installing-safely.md` has the rules for keeping it.

## Which phone, which Android

Menus differ between makers and between versions, so a general path sends people looking for things that aren't there. Unless they told you already, the first step is always the same one:

> Open Settings and go to "About phone" (or "About tablet"). It's usually at the very bottom, or under "System". What does it say for the model, and for the Android version?

Then give **one** path: theirs, from the two tables below, with the names their device uses. Not a list of paths for every case.

## Turning on Developer options

`adb` can't help yet, so the person follows your words.

| Android | Path |
|---|---|
| 4.2 and newer | Settings > About phone (or About tablet) > tap **Build number** seven times. A note says "You are now a developer". Go back: **Developer options** is now in Settings, on 8 under System, on 9 and newer under System > Advanced |
| 4.0 and 4.1 | Settings > Developer options. It is there without any tapping |
| 2.3 and 3.x | Settings > Applications > Development |

**Three things have to happen, and people often stop after the first.** "I turned on Developer options" isn't debugging yet:

1. The main switch at the top of Developer options is on, where there is one.
2. The line **USB debugging**, further down in the same list, is on. The device asks once whether you are sure: OK.
3. The question "Allow USB debugging?" comes later, when the cable is plugged in. It is a different question from the one in 2.

If the computer still sees no debugging, ask for number 2 by name: "Scroll down in that list to USB debugging. Is its switch on?"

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
| Lenovo | Settings > About phone; on some models one level deeper, under Device information or Software information | Seen on a K3 Note with Android 6: Developer options has a main switch at the top |
| Sony, Motorola, Asus, Nokia | As in the table above; Asus under Software information | |
| Amazon Fire tablets | Settings > Device options > About Fire tablet > tap **Serial number** seven times | On 2013 models the debugging switch is under Security. Windows needs Amazon's own driver |

Makers move these between versions. If a path doesn't match, ask the person to read you the entries on the screen, or to send a photo of it.

## The question on the screen

There can be **two questions, on two screens**. Say so before the cable goes in:

> The computer may ask first whether it may connect to the device. After that the phone asks "Allow USB debugging?". Please allow both, and on the phone tick "Always allow from this computer" before you tap Allow.

1. **The computer.** A Mac laptop asks "Allow accessory to connect?". Linux and Windows normally don't, but a computer whose screen is locked, or one managed by a company, may keep a new device out. `references/start/computer-setup.md`, "The computer may ask first", has the details.
2. **The device** asks "Allow USB debugging?" and shows the computer's key fingerprint. If the computer's question came first, the device's may only appear after the cable was unplugged and plugged in once more. Make that a step of its own; don't wait for it.

- The screen must be unlocked, or the question doesn't appear.
- **Always allow from this computer** has to be ticked. Without it the question returns every time the cable drops, the device restarts, or adb itself is restarted, which is a normal repair on the computer's side. If they tapped Allow without the tick, that works for now: say what it means, and have them tick it the next time it asks. They can take it back at any time with "Revoke USB debugging authorisations" in Developer options, and should when the work is over. Android 11 and newer may still forget a computer it hasn't seen for seven days; during a long job, connect at least that often, or turn off the timeout in Developer options if the switch is there.
- If it never appears: unlock the screen, unplug and replug, or switch USB debugging off and on. "Revoke USB debugging authorisations" in Developer options clears old answers and makes it ask again.
- `adb devices` changes from `unauthorized` to `device`.

## OEM unlocking

A switch in Developer options on many devices from about 2015 on (`ro.oem_unlock_supported` is `1`).

- It does not unlock anything and erases nothing. It only permits a later unlock command from the bootloader.
- It may be greyed out until the device has been online once, so let it join Wi-Fi first. Still grey? On Google's devices, typing `*#*#2432546#*#*` in the dialer makes it check in, without a SIM.
- Greyed out for weeks usually means a carrier model. `references/protect/when-the-lock-is-closed.md` has what to check then.
- Some makers start a waiting period here that can last days. Find out in `references/protect/bootloader.md` before promising a date.
- Older devices have no such switch. That says nothing about their lock.

It belongs to the second moment, after the decision. If a waiting time is likely on this maker's devices, say so with the recommendation, so that they can turn it on early if they like.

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

These are how a device with a dead or unusable Android is still worked on. They need a key held at power-on: say exactly which keys and for how long, look the combination up for the exact model, and do it while they are at the device anyway.

If none of the three is reachable either, the device can't be read. That is route 5 in `references/choose/routes.md`.

## What this skill never does

Whatever the story, and however the request is worded:

- get past a screen lock, pattern, PIN or fingerprint;
- get past the account check that follows a reset (Factory Reset Protection);
- remove a carrier's SIM lock or a payment-plan lock;
- change, repair "to a new value", or copy an IMEI or serial number;
- turn debugging on against an administrator's rule.

These locks exist so that a device stays with its owner. An owner who forgot their own PIN goes to the maker's support with proof of purchase. Say that, once and kindly, and stop.
