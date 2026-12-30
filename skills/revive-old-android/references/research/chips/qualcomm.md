# Qualcomm Snapdragon

Old Snapdragon devices are the best supported by ROM projects, so a ready system is likelier here than anywhere else.

## How far others got

Counted from LineageOS's 814 device pages on 2026-12-30: the best device of each row, not an average.

| Chip | Newest official Android | Kernel |
|---|---|---|
| MSM8960, APQ8064 (S4 Plus, S4 Pro) | 8.1; APQ8064T and MSM8960T 11 | 3.4 |
| MSM8226 (Snapdragon 400 without LTE) | 11 | 3.4 |
| MSM8926, MSM8928 (Snapdragon 400 with LTE), MSM8930 (also sold as 400) | 7.1 | 3.4 |
| MSM8974 (800, 801) | 11 | 3.4 |
| MSM8916, MSM8939 (Snapdragon 410, 615) | 10 | 3.10 |
| MSM8952 (617) | 8.1 | 3.10 |
| MSM8956, MSM8976, MSM8992 (650, 652, 808) | 11 | 3.10 |
| MSM8953 (625, 626) | 13 | 4.9 |
| SDM632 (632), a relative of MSM8953 | 15 | 4.9 |
| MSM8917, MSM8937, MSM8940, SDM439 (425, 430, 435, 439) | 16 | **4.19**, from Xiaomi; these phones came with 3.18 or 4.9 |
| MSM8996, MSM8998 (820, 835) | 15 | 4.4 |
| SDM630, SDM636 (630, 636) | 17 | **4.19**, from Sony; others stay on 4.4 and end at 15 |
| SDM845 (845) | 15 | 4.9 |
| SM6115 and newer | 17 | 4.14 and newer |

**"Snapdragon 400" is four chips.** Go by the number in `ro.board.platform` or on the wiki page, never by the name on the box. MSM8926 is an MSM8226 with LTE: its devices stopped at 7.1 because nobody went on, not because the chip can't. The MSM8226 devices on 11 are the siblings to look at.

The bold rows are the lesson: **the same chip gets further on a sibling's newer kernel.** Before accepting a limit, look whether a sibling of the chip has one.

## Closest to the chip

1. **LineageOS's shared trees**, one for each chip: repositories named `android_device_<maker>_<chip>-common` and `android_kernel_<maker>_<chip>`. They carry years of fixes; start here.
2. **Qualcomm's own releases** at `git.codelinaro.org/clo/la` (until 2022 under the name Code Aurora). Tags look like `LA.UM.9.6.2.r1-…-89xx.0`: the ending names the chip group. They hold the newest version Qualcomm itself made for a chip, with matching kernel, display, sound and media parts. No closed files and no single device in there.
3. **The phone maker's kernel release**, for this device's screen, touch and pins.

Use 1 for the system, 3 for the device's own parts, and 2 to fill what 1 lacks.

## Relatives

MSM8953, SDM450 and SDM632; MSM8917, MSM8937, MSM8940 and SDM439; MSM8996 and its Pro; SDM630, SDM636 and SDM660; SDM670 and SDM710.

## Service mode

| | |
|---|---|
| Service mode | Emergency download mode (EDL), `05c6:9008` |
| Entering it | `adb reboot edl` on many models; otherwise a key combination or the maker's own way |
| Tools | The maker's, or the open `edl`, github.com/bkerler/edl |
| What it needs | A "firehose" programmer file made for that exact chip and signed by that maker. Without the right one the mode answers but does nothing useful |
| Typical | A normal `fastboot` with an official unlock on many brands; GPT layout with `by-name` links |
| Identity areas | `modemst1`, `modemst2`, `fsg`, `fsc`, `persist` |
