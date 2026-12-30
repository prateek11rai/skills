> Made with **[revive-old-android]({{SKILL_URL}})**, an agent skill that makes old Android phones and tablets usable again. Do you have one in a drawer? `{{SKILL_INSTALL}}`

# {{SYSTEM}} for the {{DEVICE}}

Android {{ANDROID}} for a device that came with Android {{CAME_WITH}}. TODO: one or two sentences for owners: what it is good for now.

**This is a port, not a ROM built from source.** Android comes from a finished build, TODO: its name, date and link. It was unpacked, that device's drivers were taken out, this one's were put in, and it was packed again. TODO: was the kernel compiled, or is it the device's own? [How it is made](docs/how-it-is-made.md).

> [!WARNING]
> - **Only for this model.** Board `{{BOARD}}`, chip {{CHIP}}. Another board in the same case can stop working for good.
> - **Installing erases everything on the device.** Copy off what you want to keep.
> - **Something can go wrong.** The device is old, and this was tested on one unit. Make the backup first; it is the way back.

## What works

TODO: the five to ten parts an owner asks about first. Use the words of [docs/status.md](docs/status.md), which has every part and how it was checked.

| Part | State |
|---|---|
| | |

## Install

TODO: what you need, then the steps, or a link to [docs/installing.md](docs/installing.md). The backup is the first step.

## Go back to the original

TODO: the one command, and what it needs.

## Test it on yours

```sh
python3 tests/run.py device
```

It checks the parts of the connected device and changes nothing on it. Tell us what it says in an issue, also when all is well.

## What is where

```text
.
├── docs/          how it is made, hardware, status, installing, building, development
├── install/       backup, install, restore
├── kernel/        which commit of the kernel belongs to this system
├── rom/           what makes the system
├── tests/         every test; run.py starts them
└── revival.json   the card: device, chip, system, state
```

The kernel is in its own repository: [{{KERNEL_REPO}}](../../../{{KERNEL_REPO}}).

## Whose work this is

TODO: the projects and devices this started from, each with a link and its licence. Closed driver files belong to their makers.

## Licence

MIT for what was written here, see [LICENSE](LICENSE). Everything else keeps its own licence.
