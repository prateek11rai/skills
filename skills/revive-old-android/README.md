# revive-old-android

A skill for coding agents that helps you make an old Android phone or tablet useful again. You plug it in and answer a few questions; the agent does the technical part and explains it in plain words.

```sh
npx skills add prateek11rai/skills --skill revive-old-android
```

Then tell your agent something like *"I have an old Samsung tablet in a drawer, can you make it usable again?"*

## What it does

1. Looks at your computer and installs the one tool it needs, if you agree.
2. Reads the device without changing anything.
3. Finds out what exists for it: a ready system, someone's port, or a similar device to start from.
4. Tells you what is possible and how new an Android your device can run, and why.
5. Makes a checked copy of the device's own software before anything is written.
6. Installs, or ports, tests every part, and offers a lighter version for what you use it for.
7. If you like, shares the result so the next owner of the same model has it easier.

Your data on the device will be erased along the way. The skill says so clearly before it happens.

## What it won't do

Get past a screen lock, a Google account lock or a carrier lock, or work on a device that isn't yours. If a device can't be read or saved, it says so and stops.

## What you need

A computer with macOS, Linux or Windows, a USB cable that carries data, and for the first few minutes the device in your hands. Everything else is installed when it is needed, after asking.

## How far it is tested

It comes from a real port, [a 2014 tablet](https://github.com/prateek11rai/android_device_iball_7271hd70) taken from Android 4.2 to 8.1. The scripts are tested on macOS and Linux against simulated devices. Windows, and other real devices, are not tested yet. If yours goes wrong, the agent can prepare a report for you.

Licence: [MIT](LICENSE).
