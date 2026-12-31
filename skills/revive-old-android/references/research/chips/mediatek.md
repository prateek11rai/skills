# MediaTek

Phones and tablets named MT65xx, MT67xx, MT81xx, MT83xx; most no-name devices of the 2010s.

## How far others got

Counted from LineageOS's 814 device pages on 2026-12-30: the best device of each row, not an average.

| Chip | Newest official Android | Kernel |
|---|---|---|
| Everything older than about 2019: MT65xx, MT67xx, MT81xx up to MT8167, MT83xx | **None.** LineageOS never supported one officially | |
| MT8168, MT8169 (Amazon tablets) | 17 | 4.14, 5.4 |
| Helio G25, G80, G85, G95 | 17 | 4.19 and newer |
| Helio G99 and Dimensity | 17 | 5.10 and newer |

"None official" is not "none". Developers in Russia, India and South America brought many of the old chips to Android 7 and 8.1. Those builds live on 4PDA, XDA and GitHub, not on LineageOS's site.

## Closest to the chip

MediaTek publishes no source tree of its own. What comes closest, best first:

1. A phone maker's kernel release for the same chip: the maker's open-source page, or GitHub `android_kernel_<maker>_<chip>`. bq, Sony, Amazon, Xiaomi and Motorola released some.
2. A developer's port for a phone with the same chip, with kernel, device and vendor repositories. Its driver files show which Android version really works.
3. The maker's own kernel file from this device (`references/port/reading-a-kernel.md`). MediaTek kernels are readable: pins are set by calls with plain numbers.

## Relatives

| Platform | Same family |
|---|---|
| MT6582 | MT8312, MT8382 |
| MT6572 | MT8312C in some tablets: check the board, not the name |
| MT6592 | MT8392 |
| MT6735 | MT6735M, MT6735P, MT6737, MT8735 |
| MT6752 | MT6732 is the closest by its parts (Cortex-A53, Mali-T760). MT6735 and MT6753 look alike by name and have another graphics chip (Mali-T720), so their graphics drivers don't fit. One developer published Android 9 to 16 for a Lenovo P70-A with this chip in 2026: a source to study, not a build for another phone |
| MT6580 | No sister chips. But hundreds of phones have it, many on one board design: another MT6580 phone with a public kernel is the base to look for |

A port for one is the natural base for the others. Confirm with the kernel's own chip name (`/proc/cpuinfo`, `ro.board.platform`) before relying on a row.

## Service mode

| | |
|---|---|
| Service mode | The boot ROM and the preloader. For a moment after power-on the device appears as `0e8d:0003` or `0e8d:2000`, then goes on to start normally |
| Entering it | Often just a restart with the cable connected: `adb reboot`, and the tool catches the moment. Otherwise power off and connect, sometimes with a volume key held |
| Maker's tool | SP Flash Tool. Works from a "scatter" file that lists the layout. Can read back areas. **Never choose "Format".** It erases the IMEI and calibration |
| Open tool | `mtkclient`, github.com/bkerler/mtkclient, GPL 3.0. Its README lists which chips it supports and what each needs |
| Typical for old ones | No secure boot at all, so the bootloader is effectively open; a `fastboot` that knows few commands; layout as MBR with extra tables, or the maker's own; the first bootloader in the storage chip's `boot0` area |
| Identity areas | `nvram`, `nvdata`, `pro_info`, `protect_f`, `protect_s` |
| Firmware | Packages with a scatter file. Its platform and project name must match the device |

From experience: use one fresh power-on per run, because reopening the port on a preloader that already answered hangs it. A run that is killed midway can leave the device hung with a dark screen until the power key is held for a long time. On a Mac the system's serial driver takes the preloader's port, and USB tools need another way to reach it.
