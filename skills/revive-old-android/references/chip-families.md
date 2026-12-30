# Chip families

The chip decides how a device is backed up, repaired and ported. Read this after the device report names the chip, and before choosing a way to read the storage.

- [Recognising the family](#recognising-the-family)
- [Service modes](#service-modes)
- [MediaTek](#mediatek)
- [Qualcomm Snapdragon](#qualcomm-snapdragon)
- [Samsung](#samsung)
- [Unisoc, formerly Spreadtrum](#unisoc-formerly-spreadtrum)
- [Allwinner](#allwinner)
- [Rockchip](#rockchip)
- [Others](#others)
- [Before using any service-mode tool](#before-using-any-service-mode-tool)

## Recognising the family

`scripts/read_device.py` guesses it. By hand:

| Family | In the properties | USB maker number |
|---|---|---|
| MediaTek | `ro.hardware` or `ro.board.platform` starts with `mt`; `ro.mediatek.platform` exists | `0e8d` |
| Qualcomm | `ro.hardware=qcom`; platform `msm…`, `apq…`, `sdm…`, `sm…` | `05c6` |
| Samsung Exynos | `ro.hardware` such as `universal…`, `smdk…`, `samsungexynos…`; `ro.chipname=exynos…` | `04e8` |
| Unisoc / Spreadtrum | `sc…`, `sp…`, `ums…` | `1782` |
| Allwinner | `sun…i`, `exdroid`, names like `nuclear`, `fiber`, `polaris` | `1f3a` |
| Rockchip | `rk…` | `2207` |
| HiSilicon Kirin | `hi…`, `kirin…` | `12d1` |
| Nvidia Tegra | `tegra…`, or code names such as `grouper` | `0955` |
| Intel Atom | `x86` in the ABI list | `8087` |
| Amlogic | `amlogic`, `meson…` | `1b8e` |

The maker number shown while Android runs is often the brand's, not the chip's. The chip's own number appears in its service mode.

## Service modes

Most chips have a mode built into the chip itself that answers over USB before any software on the storage runs. Makers use it in the factory and in repair shops. It matters here for two reasons: it can copy the storage of a device without root, and it can repair a device whose software no longer starts.

It is also the most dangerous place to work in. The same tool that reads can erase everything including the identity areas, and a wrong first bootloader written there is final on some chips.

`scripts/doctor.py` recognises the common service-mode USB numbers when a device shows up in one.

## MediaTek

Phones and tablets named MT65xx, MT67xx, MT81xx, MT83xx; most no-name devices of the 2010s.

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

MediaTek devices come in families that share almost everything: the MT6582 phone chip and the MT8312 and MT8382 tablet chips are the same platform. A port for one is the natural base for the others.

## Qualcomm Snapdragon

| | |
|---|---|
| Service mode | Emergency download mode (EDL), `05c6:9008` |
| Entering it | `adb reboot edl` on many models; otherwise a key combination or the maker's own way |
| Tools | The maker's, or the open `edl`, github.com/bkerler/edl |
| What it needs | A "firehose" programmer file made for that exact chip and signed by that maker. Without the right one the mode answers but does nothing useful |
| Typical | A normal `fastboot` with an official unlock on many brands; GPT layout with `by-name` links |
| Identity areas | `modemst1`, `modemst2`, `fsg`, `fsc`, `persist` |

Old Snapdragon devices are the best supported by ROM projects, so route 1 is likelier here than anywhere else.

## Samsung

Exynos or Snapdragon, the way in is Samsung's own.

| | |
|---|---|
| Service mode | Download mode, `04e8:685d`, with Samsung's own protocol instead of fastboot |
| Entering it | `adb reboot download`, or a key combination |
| Tools | Samsung's Odin on Windows; the open Heimdall, github.com/Benjamin-Dobell/Heimdall, which is old and may have to be built from source |
| Limits | It writes; it doesn't read the storage back. A backup needs root or a recovery |
| Typical | Devices before 2015 mostly have no lock. Later ones have the "OEM unlocking" switch. Many models sold by US carriers can't be unlocked at all |
| Lasting effect | Starting unofficial software sets the Knox bit for good; some Samsung features stop working. See `bootloader.md` |
| Identity areas | `efs`, on newer ones also `sec_efs` |

Model numbers matter more than names with Samsung: a "Galaxy Tab" exists in a dozen hardware variants, and a build for one bricks another.

## Unisoc, formerly Spreadtrum

Chips named SC77xx, SC88xx, SC98xx, later Unisoc T-series. Cheap phones and tablets.

| | |
|---|---|
| Service mode | Download mode, `1782:4d00` |
| Tools | The maker's ResearchDownload and UpgradeDownload on Windows, with `.pac` firmware packages. Open tools exist, less mature than MediaTek's |
| Typical | Little ROM work exists for these chips. Research carefully before offering more than route 4 |

## Allwinner

Tablets and boxes with A10, A13, A20, A23, A31, A33, A64.

| | |
|---|---|
| Service mode | FEL, `1f3a:efe8` |
| Tools | The open `sunxi-tools` (`sunxi-fel`), github.com/linux-sunxi/sunxi-tools; the maker's PhoenixSuit and LiveSuit |
| Useful property | Most of these start from a memory card before the built-in storage. A trial system on a card leaves the device untouched: the safest kind of experiment there is |
| Knowledge | The linux-sunxi community documented hundreds of these tablets, including which boards hide behind which brand |

## Rockchip

RK29xx, RK30xx, RK31xx, RK32xx, RK33xx tablets and boxes.

| | |
|---|---|
| Service mode | Loader mode and, below it, MaskROM mode, `2207:…` |
| Tools | The open `rkdeveloptool`, github.com/rockchip-linux/rkdeveloptool; the maker's Windows tools |
| Useful property | In loader mode the storage can be read as well as written. A "parameter" file holds the layout |

## Others

| Family | Note |
|---|---|
| HiSilicon Kirin (Huawei, Honor) | The official unlock codes ended in 2018. Without an unlocked bootloader, route 4 is usually the answer |
| Nvidia Tegra | Nexus 7 (2012), Shield and some tablets: well supported by ROM projects. Its service mode needs device-specific files |
| Intel Atom | x86 builds only. Some of these tablets have a PC-style start-up and can run ordinary Linux |
| Amlogic | TV boxes and a few tablets. Many start from a memory card |
| TI OMAP, Marvell, others | Rare. Rely on what was done for the exact model |

## Before using any service-mode tool

1. Read the tool's own README for this chip, today. Support and commands change, and old chips have special cases.
2. Take the tool from its official repository or a package manager, never from a firmware bundle.
3. The first command is a read: print the partition table or the chip's information. If that doesn't match the device report, stop.
4. Copy first. Write nothing in the same session as the first read.
5. Never format, never "download all" with a package that wasn't proven to belong to this hardware version.
6. Battery above half; some modes don't charge.
7. One run per power-on, and let runs finish.
8. If entering the mode needs a key held, plan it for the hands-on window and say exactly what to hold and for how long.
