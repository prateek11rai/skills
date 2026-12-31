# Which chip, and what it decides

The chip decides more than the brand on the back: which systems can exist, which device is a sibling, how a copy is made, how a repair works. Find the family here, then read its one page in `references/research/chips/`.

- [Recognising the family](#recognising-the-family)
- [Service modes](#service-modes)
- [Before using any service-mode tool](#before-using-any-service-mode-tool)

## Recognising the family

`scripts/read_device.py` guesses it. By hand:

| Family | In the properties | USB maker number | Page in `references/research/chips/` |
|---|---|---|---|
| MediaTek | `ro.hardware` or `ro.board.platform` starts with `mt`; `ro.mediatek.platform` exists | `0e8d` | `mediatek.md` |
| Qualcomm | `ro.hardware=qcom`; platform `msm…`, `apq…`, `sdm…`, `sm…` | `05c6` | `qualcomm.md` |
| Samsung Exynos | `ro.hardware` such as `universal…`, `smdk…`, `samsungexynos…`; `ro.chipname=exynos…` | `04e8` | `samsung.md` |
| Unisoc, Spreadtrum | `sc…`, `sp…`, `ums…` | `1782` | `unisoc.md` |
| Allwinner | `sun…i`, `exdroid`, names like `nuclear`, `fiber`, `polaris` | `1f3a` | `allwinner.md` |
| Rockchip | `rk…` | `2207` | `rockchip.md` |
| Amlogic | `amlogic`, `meson…` | `1b8e` | `others.md` |
| HiSilicon Kirin | `hi…`, `kirin…` | `12d1` | `others.md` |
| Nvidia Tegra | `tegra…`, or code names such as `grouper` | `0955` | `others.md` |
| Intel Atom | `x86` in the ABI list | `8087` | `others.md` |
| TI OMAP, Marvell and the rest | `omap…`, `pxa…` | | `others.md` |

The maker number shown while Android runs is often the brand's, not the chip's. The chip's own number appears in its service mode.

Each page has the same parts: how far others got with it, where the source closest to the chip is, which chips are relatives, how its service mode behaves, and which areas hold the device's identity.

## Service modes

Most chips have a mode built into the chip itself that answers over USB before any software on the storage runs. Makers use it in the factory and in repair shops. It matters here for two reasons: it can copy the storage of a device without root, and it can repair a device whose software no longer starts.

It is also the most dangerous place to work in. The same tool that reads can erase everything including the identity areas, and a wrong first bootloader written there is final on some chips.

`scripts/doctor.py` recognises the common service-mode USB numbers when a device shows up in one.

## Before using any service-mode tool

1. Read the tool's own README for this chip, today. Support and commands change, and old chips have special cases.
2. Take the tool from its official repository or a package manager, never from a firmware bundle.
3. The first command is a read: print the partition table or the chip's information. If that doesn't match the device report, stop.
4. Copy first. Write nothing in the same session as the first read.
5. Never format, never "download all" with a package that wasn't proven to belong to this hardware version.
6. Battery above half; some modes don't charge.
7. One run per power-on, and let runs finish.
8. If entering the mode needs a key held, plan it for a moment when the person is at the device anyway, and say exactly what to hold and for how long.
