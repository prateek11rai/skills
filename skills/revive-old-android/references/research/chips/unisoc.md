# Unisoc, formerly Spreadtrum

Chips named SC77xx, SC88xx, SC98xx, later Unisoc T-series. Cheap phones and tablets.

## How far others got

No device with one of these chips is among LineageOS's 814 pages. Unofficial work is thin. Devices that came with Android 8 or newer can often start a generic system image, which needs an unlocked bootloader.

## Closest to the chip

Unisoc publishes no source tree. Some phone makers released a kernel for a model; search `android_kernel_<maker>_<chip>` and the maker's open-source page. Otherwise the kernel file of this device is the best source there is (`references/port/reading-a-kernel.md`).

## Service mode

| | |
|---|---|
| Service mode | Download mode, `1782:4d00` |
| Tools | The maker's ResearchDownload and UpgradeDownload on Windows, with `.pac` firmware packages. Open tools exist, less mature than MediaTek's |
| Typical | Little ROM work exists for these chips. Research carefully before promising more than the present system made pleasant |
