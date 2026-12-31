<p align="center">
  <img src="../../docs/images/revive-old-android/banner.png" alt="A drawing: at a workbench by moonlight, the author looks at an old tablet whose screen has just lit up" width="100%">
</p>

# revive-old-android

An old Android phone or tablet in a drawer, too slow and too old for today's apps? Plug it in and let your coding agent make it useful again. It does the technical part and explains it in plain words; you answer a few questions.

```sh
npx skills add prateek11rai/skills --skill revive-old-android
```

Then say something like *"I have an old Samsung tablet in a drawer, can you make it usable again?"*

## What happens

1. **Look.** It sets up your computer and reads the device, without changing anything.
2. **Search.** What exists for this device, for its relatives, and for its chip.
3. **Choose.** It recommends one way and says why, in words you can check. The newest version isn't always the best one.
4. **Protect.** A checked copy of the device's own software, before anything is written.
5. **Do it.** Install, or port, then test every part.
6. **Finish.** A lighter version for what you use it for, and, if you like, share it so the next owner has it easier.

> [!WARNING]
> **Everything on the device gets erased** once you have decided to go ahead. Copy off what you want to keep.
>
> **Something can go wrong.** These are old devices, and the skill may be the first to try yours. It makes a checked copy of the original software first, but a device can still end up not starting. Please be careful, and only use one you can do without.
>
> Looking, searching and choosing change nothing. You get this warning again with the decision, and once more before the first write.

## How it chooses

Three words first. The **kernel** is the innermost part of the software, made for one chip. A **port** is a system that somebody adapts to a device it wasn't made for. A **generic system** is one Android that fits many newer devices, because their maker's own parts stay in place.

If what you want works with what is on the device already, it says so and leaves the system alone.

No system is the default, not even LineageOS. It asks what you need, then looks for what is closest to your device:

| What exists | What it does |
|---|---|
| A good system made for your exact device | Installs it |
| Nothing, but your device came with Android 9 or newer | A generic system on the maker's own kernel |
| Nothing, but a relative has one, or the chip's maker published a kit | A port: their base, your device's screen, touch and battery values |
| No kernel source at all | Reads the kernel file that is on your device, and takes the values from there |
| A chip that runs ordinary Linux, and no need for Android apps | Linux |
| None of these | Makes the present system pleasant, or gives the device one good job |

"Not possible" is its last answer, after these have been tried, and it says what would change it.

## What gets built, and what doesn't

Nobody compiles Android here. That needs a big computer and days, and it isn't necessary.

- **A ready or generic system** is installed as its project published it.
- **A port** takes a finished Android that was made for another device, unpacks it, takes that device's drivers out, puts yours in, and packs it again. A laptop does that in seconds; finding out what to change is the work, and takes days to weeks.
- **The kernel** is the only big part that may be compiled, from the published source of a related device. It takes minutes. If your device's own kernel can stay, not even that.

So the two repositories a port can end in hold a changed, finished system and its kernel. They aren't a custom ROM built from source, and their front pages say so.

## When the lock is closed

Many makers lock their devices. The skill looks for the official way first, then through a list: saved codes, archived pages, devices that never had a lock. An unofficial tool is neither banned nor trusted. The skill checks what it does, whether its source is public, who used it on exactly your model, and what happens if it fails. Then it tells you the risk, and you decide.

## What it won't do

Get past a screen lock, a Google account lock or a carrier lock, or work on a device that isn't yours.

## What you need

A computer with macOS, Linux or Windows, a USB cable that carries data, and for the first few minutes the device in your hands. The agent installs the rest when it is needed, and asks before each one:

| Tool | Needed? | For |
|---|---|---|
| adb, with fastboot | Required | Talking to the device |
| Python 3.9 or newer | Recommended | The helper scripts; the same steps can be done by hand |
| The chip's own tool, such as mtkclient or Heimdall | Only for some devices | Reaching a device when the normal ways don't work |
| Git, LLVM, and Docker on Linux, Colima on a Mac or WSL 2 on Windows | Only for a port | Building the kernel, and reading the original one |
| [gh](https://cli.github.com) | Optional | Sharing your port, and sending reports |
| [REA](https://github.com/morluto/rea), another skill | Optional | A deeper look into closed files |

The scripts need no Python packages. A port also takes about 20 GB of free disk space and many hours.

## How far it is tested

It comes from a real port, [a 2014 tablet](https://github.com/prateek11rai/android_device_iball_7271hd70) taken from Android 4.2 to 8.1. The scripts are tested on macOS and Linux against simulated devices. Windows, and other real devices, are not tested yet. If yours goes wrong, the agent can prepare a report for you.

Ports made with it can be shared: two repositories, for the system and the kernel, that start with a line pointing here.

Licence: [MIT](LICENSE).
