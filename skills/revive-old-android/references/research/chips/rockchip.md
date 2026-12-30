# Rockchip

RK29xx, RK30xx, RK31xx, RK32xx, RK33xx tablets and boxes.

## How far others got

No official LineageOS. That is not the end here, because **the chip's maker publishes more than the ROM projects do**:

| Chip | What exists |
|---|---|
| RK3066, RK3188 | Android 4.4 to 5.1 from old community work; the standard kernel starts on some boards |
| RK3288 | Rockchip's kit for Android 7.1 is public through Firefly (`gitlab.com/TeeFirefly/FireNow-Nougat`); makers of signs and boxes ship Android 8.1 on this chip; the standard kernel and the open graphics driver Panfrost cover it |
| RK3399 | Makers of small computers publish kits for several newer versions; also well covered by the standard kernel |

## Closest to the chip

1. **A kit from a maker of small computers** with the same chip (Firefly, Radxa and others): complete Android with matching kernel and closed graphics files. Start from the newest whose downloads still work.
2. **Rockchip's own kernel**, `github.com/rockchip-linux/kernel`, with branches from 3.10 to 6.12, still worked on.
3. **The standard kernel** with Panfrost (Mali-T760 and newer) or Lima (Mali-400, Mali-450), for Linux instead of Android.

Take the screen, touch and power chip settings from the tablet's own kernel image: on Android 5 and newer they sit in its hardware description, which `scripts/kernel_facts.py` writes out.

## Service mode

| | |
|---|---|
| Service mode | Loader mode and, below it, MaskROM mode, `2207:…` |
| Tools | The open `rkdeveloptool`, github.com/rockchip-linux/rkdeveloptool; the maker's Windows tools |
| Useful property | In loader mode the storage can be read as well as written. A "parameter" file holds the layout |
