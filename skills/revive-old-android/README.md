<p align="center">
  <img src="../../docs/images/revive-old-android/banner.svg" alt="A drawing: at a workbench at night, someone holds an old tablet that has just come back to life" width="100%">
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

Your data on the device will be erased along the way. The skill says so clearly before it happens.

## How it chooses

Three words first. The **kernel** is the innermost part of the software, made for one chip. A **port** is a system that somebody adapts to a device it wasn't made for. A **generic system** is one Android that fits many newer devices, because their maker's own parts stay in place.

If what you want works with what is on the device already, it says so and leaves the system alone.

No system is the default, not even LineageOS. It asks what you need, then looks for what is closest to your device:

| What exists | What it does |
|---|---|
| A good system made for your exact device | Installs it |
| Nothing, but your device came with Android 8 or newer | A generic system on the maker's own kernel |
| Nothing, but a relative has one, or the chip's maker published a kit | A port: their base, your device's screen, touch and battery values |
| No kernel source at all | Reads the kernel file that is on your device, and takes the values from there |
| A chip that runs ordinary Linux, and no need for Android apps | Linux |
| None of these | Makes the present system pleasant, or gives the device one good job |

"Not possible" is its last answer, after these have been tried, and it says what would change it.

## What it won't do

Get past a screen lock, a Google account lock or a carrier lock, or work on a device that isn't yours.

## What you need

A computer with macOS, Linux or Windows, a USB cable that carries data, and for the first few minutes the device in your hands. Everything else is installed when it is needed, after asking. Only a port asks more of the computer: about 20 GB of free disk space, many hours, and Docker or something like it.

## How far it is tested

It comes from a real port, [a 2014 tablet](https://github.com/prateek11rai/android_device_iball_7271hd70) taken from Android 4.2 to 8.1. The scripts are tested on macOS and Linux against simulated devices. Windows, and other real devices, are not tested yet. If yours goes wrong, the agent can prepare a report for you.

Licence: [MIT](LICENSE).
