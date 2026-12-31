# Reading the device

The first pass only reads. Nothing is installed, nothing is tapped, nothing is written. Read this when USB debugging works and before any research.

- [Run it](#run-it)
- [What is read](#what-is-read)
- [What the findings mean](#what-the-findings-mean)
- [What to tell the person](#what-to-tell-the-person)
- [By hand, without Python](#by-hand-without-python)

## Run it

```sh
python3 scripts/read_device.py --out "DEVICE_FOLDER/1-original/report"
```

It runs a fixed list of read commands through `adb shell`, keeps every raw answer in `report/raw/`, and writes `summary.json` and `summary.md`. The raw files hold the serial number and may hold network addresses, so the report folder is private. `summary.md` leaves those out and can be shown.

Old Android answers "success" to every adb command, whatever happened. The script therefore reads text, never exit codes. Do the same by hand.

## What is read

| Question | Where from |
|---|---|
| Maker, model, code name, board | `getprop`: `ro.product.brand`, `.model`, `.device`, `.board`, `ro.build.fingerprint` |
| Android version, security patch date | `ro.build.version.release`, `.sdk`, `.security_patch` |
| Who signed the system | `ro.build.tags` (`release-keys` or `test-keys`), `ro.build.type` |
| Chip | `ro.hardware`, `ro.board.platform`, `ro.mediatek.platform`, `ro.chipname`, `ro.soc.model`, `/proc/cpuinfo` |
| 32 or 64 bit | `ro.product.cpu.abilist`, `ro.product.cpu.abi` |
| Kernel | `/proc/version`, `/proc/config.gz` if it exists |
| Memory, storage | `/proc/meminfo`, `/proc/partitions`, `df`, `/sys/block/*/size` |
| Storage layout | The `by-name` folders under `/dev/block`, `/proc/dumchar_info` (old MediaTek), `/proc/mtd`, `/proc/emmc`, `/proc/mounts`, any `fstab` |
| Bootloader lock, as far as Android knows | `ro.boot.verifiedbootstate`, `ro.boot.flash.locked`, `ro.boot.vbmeta.device_state`, `ro.oem_unlock_supported`, `sys.oem_unlock_allowed` |
| Newer layouts | `ro.treble.enabled`, `ro.build.ab_update`, `ro.boot.slot_suffix`, `ro.boot.dynamic_partitions`, `ro.crypto.state` |
| Root | `id`, whether a `su` program exists |
| Hardware parts | `/proc/modules`, `/proc/bus/input/devices`, names under `/sys/bus/i2c/devices`, `dumpsys sensorservice`, `pm list features` |
| Drivers the kernel knows | The names under `/sys/bus/platform/devices` and `/sys/bus/platform/drivers` |
| The maker's hardware files | File names only: the HAL folders (`/system/lib/hw`, `/vendor/lib/hw`), the firmware folders, the kernel-module folders |
| Screen | `wm size`, `wm density` |
| Battery | `dumpsys battery`, the `uevent` files under `/sys/class/power_supply` |
| Other | `getenforce`, and the names of apps the person installed (kept in `raw/` only, never in the summary) |
| What the maker installed | `pm list packages -s -f` |

Keep the chip names you find here: touch, sensors, cameras, radio. They are the search words for the research and the checklist for a port.

## What the findings mean

| Finding | What it means for the route |
|---|---|
| `ro.build.tags` is `test-keys` on the maker's own build | The maker signed the system with the public test keys from Android's source. On Android 4.x that opens a way to copy the storage without root: an app signed with the same public keys may run as the `system` user. See `references/protect/backup.md` |
| `ro.build.type` is `userdebug` or `eng` | `adb root` may simply work. Try it before anything more complicated |
| A `su` program exists | Already rooted. Partitions can be copied directly |
| `ro.treble.enabled` is `true` | The maker's driver files are kept apart from the system, so a generic system image may run without a port. `ro.product.first_api_level` tells the Android it came with: 28 (Android 9) or more is Google's condition for generic images; 26 and 27, or Treble by an update, are worth a test. See `references/choose/routes.md` |
| `ro.boot.verifiedbootstate` is `green`, `ro.boot.flash.locked` is `1` | Bootloader locked. `orange` or `0`: unlocked |
| None of the lock properties exist | Common up to about Android 6. It says nothing either way: some have no lock at all, others refuse. Ask the bootloader itself, see `references/protect/bootloader.md` |
| `ro.oem_unlock_supported` is `1` | Developer options has an "OEM unlocking" switch. It is turned on after the decision for a new system, not for a look |
| `ro.build.ab_update` is `true`, or a slot suffix exists | Two copies of the system (A/B) and no recovery partition. Install steps differ; follow the ROM's own guide exactly |
| `ro.boot.dynamic_partitions` is `true` | One "super" partition holds the system. Came with Android 10 or newer |
| Only `armeabi-v7a` in the ABI list | A 32-bit device. It needs a 32-bit system; many current builds are 64-bit only |
| `x86` in the ABI list | An Intel chip. Far fewer systems exist for it |
| Memory under 1 GB | Android 8 and newer will be slow or won't fit. Aim lower, or make the present system pleasant |
| Memory about 1 GB | Android 8.1 runs with compressed swap. Newer versions get tight |
| System partition smaller than the new system | The layout would have to change, which is the riskiest kind of write. Prefer a system that fits. The port this skill comes from fitted 773 MB into 831 MB |
| Kernel 3.4 to 3.18 | Old, but Android up to 11 has been made to run on such kernels with backported features. Android 12 and newer need eBPF, which in practice means kernel 4.4 or newer. Take this as a rule of thumb and check what devices with the same chip reached |
| The product name (`ro.product.name`, `ro.build.product`) differs from the model | Use it as a search word too. Makers and developers often name firmware and source after it, or after the board, and never after the name on the box |
| The clock is years behind | The battery was empty for long. Web pages and accounts fail until the date is right; Wi-Fi usually sets it |
| No `by-name` folder is readable | Normal without root. Old MediaTek devices often still give the names in `/proc/emmc`, and the report uses them. The layout comes later, from the backup or the firmware |

The chip family decides the tools for backup and repair. `references/research/which-chip.md` has how to recognise each one and what is typical for it.

## What to tell the person

After the read, give them a short picture in their words, and say that nothing was changed:

> Here is what your device told me. I only read; nothing on it changed.
>
> - It is a **[maker] [model]** from about [year], running **Android [version]**. Its maker stopped updating it in [year].
> - Inside: a **[chip]** chip, **[n] GB** of memory, **[n] GB** of storage. That is [enough for / tight for / too little for] a newer Android.
> - Its lock (the bootloader) is **[open / closed / not known yet]**.
> - Next I look up what other people have already built for this model, and I make the copy of its software. You don't need to do anything for that.

Don't promise a result yet. The research decides.

## By hand, without Python

Run these one at a time and save the answers into `1-original/report/raw/`:

```sh
adb -s SERIAL shell getprop
```

```sh
adb -s SERIAL shell cat /proc/version /proc/cpuinfo /proc/meminfo /proc/partitions /proc/mounts
```

```sh
adb -s SERIAL shell ls -l /dev/block/by-name /dev/block/platform/*/by-name /dev/block/bootdevice/by-name
```

```sh
adb -s SERIAL shell cat /proc/modules /proc/bus/input/devices
```

```sh
adb -s SERIAL shell dumpsys battery
```

`adb shell` on Android 4 and older ends lines with an extra carriage return and reports no errors. Compare text, not exit codes.
