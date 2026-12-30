> Made with **[revive-old-android]({{SKILL_URL}})**, an agent skill that makes old Android phones and tablets usable again. Do you have one in a drawer? `{{SKILL_INSTALL}}`

# Linux for the {{DEVICE}}

The kernel for Android {{ANDROID}} on board `{{BOARD}}`, chip {{CHIP}}. The system around it is in [{{DEVICE_REPO}}](../../../../{{DEVICE_REPO}}).

This is the one part of the port that is compiled from source; the Android around it is a finished build, unpacked and changed.

TODO: which version, which device's kernel it started from, and where the missing drivers came from.

> [!WARNING]
> **Only for this model.** Another board can have a different screen, touch chip or battery. A wrong charging voltage is dangerous.

## Drivers

| Part | Chip | Origin | State |
|---|---|---|---|
| Screen | TODO | | |
| Touch | | | |
| Battery, charging | | | |
| Storage, keys, sleep | | | |

## Build and check it

TODO: one command to build it. Then compare its values with the original kernel's:

```sh
python3 tools/{{CODE}}/check.py
```

[How the check works, and how to try a kernel on the device](../tools/{{CODE}}/README.md).

## Whose work this is

TODO: the kernel it is a fork of, and each driver's source, with links.

GPL 2.0, as Linux is.
