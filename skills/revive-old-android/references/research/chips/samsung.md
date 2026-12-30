# Samsung

Exynos or Snapdragon, the way in is Samsung's own.

## How far others got

Counted from LineageOS's 814 device pages on 2026-12-30: the best device of each row, not an average.

| Exynos | Newest official Android | Kernel |
|---|---|---|
| 4210, 4412 (Galaxy S II, S III, Note II) | 7.1 | 3.0 |
| 5420, 5422, 5433, 7420 | 7.1 | 3.4, 3.10 |
| 7578, 7580 | 10 | 3.10 |
| 7880 | 11 | 3.18 |
| 8890 | 7.1 | 3.18 |
| 7904 | 15 | 4.4 |
| 9810 | 13 | 4.9 |
| 850, 9609, 9820, 9825, 990 and newer | 17 | 4.14 and newer |

Look at the chip, not the year or the price: the cheaper 7880 got four versions further than the 8890 of the flagship. For Galaxy devices with a Snapdragon, see `references/research/chips/qualcomm.md`. Unofficial builds often go one or two versions further than this table; judge them one by one.

## Closest to the chip

1. LineageOS's kernels named after the platform: `android_kernel_samsung_smdk4412`, `…_universal7580`, `…_exynos9820`.
2. Samsung's own kernel source for the exact model number at opensource.samsung.com. Samsung publishes one for nearly every model, so "no source" is rare here.
3. Samsung released no complete tree for the chip itself. Closed files come from the newest firmware of a model with the same Exynos.

## Service mode

| | |
|---|---|
| Service mode | Download mode, `04e8:685d`, with Samsung's own protocol instead of fastboot |
| Entering it | `adb reboot download`, or a key combination |
| Tools | Samsung's Odin on Windows; the open Heimdall, github.com/Benjamin-Dobell/Heimdall, which is old and may have to be built from source |
| Limits | It writes; it doesn't read the storage back. A backup needs root or a recovery |
| Typical | Devices before 2015 mostly have no lock. Later ones have the "OEM unlocking" switch. For many models sold by US carriers Samsung offers no unlock |
| Lasting effect | Starting unofficial software sets the Knox bit for good; some Samsung features stop working. See `references/protect/bootloader.md` |
| Identity areas | `efs`, on newer ones also `sec_efs` |
Model numbers matter more than names with Samsung: a "Galaxy Tab" exists in a dozen hardware variants, and a build for one bricks another.
