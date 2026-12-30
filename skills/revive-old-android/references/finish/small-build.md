# A lighter build for what the person does

Offer this when the full system works end to end, not before. Old devices have little memory, and a system cut down to one person's use feels better than a complete one.

- [First the full build](#first-the-full-build)
- [Ask what it is for](#ask-what-it-is-for)
- [What can go and what must stay](#what-can-go-and-what-must-stay)
- [Settings that make it calm](#settings-that-make-it-calm)
- [How to build it](#how-to-build-it)
- [What it really gains](#what-it-really-gains)
- [After the build](#after-the-build)

## First the full build

The full build has everything the device can do, switched on by default. It is what other owners of the model can use, and it is where every fix goes. The lighter build is the full one minus a list, plus a few settings. Never fix something only in the lighter build.

On a ready-made ROM the same idea applies without building: most of the list below can be switched off with settings and `pm disable-user`, reversibly.

## Ask what it is for

One message, plain questions:

> Now that it works, I can make it lighter for what you actually do. What do you want this device for? For example: reading books or comics, videos, music, the web, video calls, a kitchen or bedside screen, a child's device.
>
> And tell me what you will never use on it: phone calls and SMS, location, camera, Bluetooth, radio.

Then propose a list and let them strike things from it:

> For reading and video I would remove: [list]. I would keep: Wi-Fi, storage, Bluetooth, headphones, the browser. Developer settings stay in the menu, but USB debugging is off for anyone who installs this build. Anything you want back?

Go through open points one by one until none is left: wallpaper, keyboard, sounds, screen timeout, what sits on the home screen.

Then the warning, before the yes, because the device works now and this changes it again:

> This replaces the system once more. I keep the full version next to it, so we can go back. [Your apps and files stay. / Everything on it is erased, so copy off what you added since.] It is still an old device and something can go wrong; please leave it on the cable until I say it's done. Shall I?

Say only the half that is true for this build. When nothing gets rebuilt and apps are only switched off, one line is enough: "I can switch each of them back on."

## What can go and what must stay

| Usually safe to remove | Check first |
|---|---|
| Apps nobody asked for: e-mail, calendar, recorder, FM radio, the maker's or project's promotional apps | That no other app needs them |
| Features the device or person doesn't use: casting, hotspot, printing, multiple users, backup to an account | That the settings app doesn't crash on a missing page |
| Location and compass, when not wanted | Switch them off and lock the setting, and remove their parts |
| Live wallpapers, extra themes, sound effects | Nothing |

| Keep | Why |
|---|---|
| The settings app, the launcher, the system bar, the keyboard | Obvious, and each has been removed by accident somewhere |
| Wi-Fi, storage, power and battery services | Everything depends on them |
| The browser engine (WebView) | Logins and many apps use it |
| Developer options | The way back in over USB |
| Clock, calculator, files | Small, and missed when gone |

Things learned the slow way:

- **The parts of Android lean on each other without saying so.** Removing Wi-Fi Direct made the display service crash at every start, because casting was still there. Remove a feature together with what uses it.
- **Watch the crash log after every removal**, right after a start.
- **Hide what can't work.** If a setting is offered for hardware the device doesn't have, hide the switch. If something can't be removed, grey it out or turn it off and lock it.
- **An empty first home page made the launcher ignore long presses** after a rotation. Leave one icon there.
- **A service that runs at start costs memory all day.** An app that only takes storage costs nothing until opened. Remove the first kind first.
- **Notices that advertise the project itself** (security reminders, statistics prompts, update offers for another device) don't belong in a quiet build. Statistics should be off unless the person was asked.

## Settings that make it calm

Set once, at the first start, so the person's later choices are kept:

| Setting | For a reading device |
|---|---|
| Colours | Dark |
| Sounds | Vibrate, no touch sounds |
| Screen off after | 5 minutes |
| Animations | Half as long |
| Radios at first start | Airplane mode with Wi-Fi on |
| Battery saver | From 15 % |
| Warm colours in the evening | Available, off until they turn it on |
| Home screen | The few apps they named, nothing else |
| Wallpaper | One they like; ask |

## How to build it

- **A list of what goes, each line with its reason,** and one script of settings. That is all the lighter build is.
- **The build stops when a name in the list doesn't exist.** A typo then can't silently leave something in, and a renamed part can't silently stay out.
- **Both builds come from the same sources at the same time** and ship together. A test of what they share covers both; what differs is tested on each.
- **The lighter build doesn't stand in for the full one.** Each has parts the other lacks, and each has failed alone.

## What it really gains

Say what was measured, not what was hoped. On that tablet the lighter build freed about 24 MB of memory and five seconds of start-up, and apps opened equally fast in both. The real gain was calm: fewer things running, fewer notices, nothing to switch off by hand.

Measure before and after: memory free after start, time to the home screen, time to open the person's main app, pictures dropped while scrolling.

## After the build

- **The person's own apps are installed afterwards and never shipped in the build:** their reading app, its add-ons, their accounts. A build that others may use holds nothing of one person's.
- They type their Wi-Fi password and logins themselves, on the device.
- Put their apps on the first page, and check each opens and can save a file.
- Tell them how to use it day to day, including the unglamorous parts: "switch it off overnight; asleep it empties in about a day".
