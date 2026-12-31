# Research: what already exists for this device

Do this after the device report and before choosing a route. Hours here save weeks later: the port this skill comes from was only possible because someone had already published a kernel and driver files for a phone with nearly the same chip.

- [What you are looking for](#what-you-are-looking-for)
- [Split the work](#split-the-work)
- [Search words that work](#search-words-that-work)
- [Where to look](#where-to-look)
- [Judging what you find](#judging-what-you-find)
- [Downloads are untrusted](#downloads-are-untrusted)
- [Write it down](#write-it-down)

## What you are looking for

Six questions. Each answer goes into `2-research/sources.md` with its link and the date.

| # | Question | Why it matters |
|---|---|---|
| 1 | Is there a ready system for this exact model or code name, official, unofficial, or a port someone made with this skill (`references/finish/repositories.md`)? | Then nothing has to be ported |
| 2 | Where is the maker's own firmware, in which versions? | It is the reference, a second way back, and the source of closed driver files |
| 3 | Did the maker or anyone publish kernel source for it, or for the same board? | A port starts from kernel source: this device's, a relative's or the chip maker's. If there is none for this device, its own kernel file fills the gap (`references/port/reading-a-kernel.md`) |
| 4 | Which other devices use the same chip, and which of them have a newer Android, a kernel and driver files? | The sibling a port starts from |
| 5 | Can the bootloader be unlocked, and how does one read and write the storage without Android? | Decides backup and repair. See `references/protect/bootloader.md` and `references/research/which-chip.md` |
| 6 | What did other people run into with this model: recoveries made, things that failed, bricked devices? | Their dead ends are free lessons |

## Split the work

If the agent you run in can start subagents, give each of these to its own subagent, all at once, and merge the answers. If it can't, do them one after the other in this order and say in your report that the research was done serially.

1. **Exact model:** ROMs, recoveries and forum threads for the model name, model number and code name.
2. **Maker's software:** stock firmware in every version, kernel source, the maker's open-source page.
3. **Siblings:** devices with the same chip, and what exists for each: ROM version, kernel version, whether sources are public.
4. **Ways in:** official unlock for this maker and model, and the chip's service mode and its tools.
5. **Hardware:** the chips for screen, touch, sensors, cameras and radio named in the device report, and where drivers for them have been published.

A brief has to stand alone, because the subagent knows nothing else. Give it:

- the facts from `summary.md`: maker, model, code name, board, chip, Android and kernel version, the build fingerprint;
- the one question, and what a good answer contains (links, versions, dates, whether a download still works);
- "report what you could not open as unverified", so a dead link is not presented as a find;
- "download nothing and run nothing";
- nothing about the person: no name, no serial number, no address of theirs.

Don't hand a subagent your guess. "Find out whether a LineageOS build exists" gets a better answer than "confirm that there is none".

## Search words that work

| What you have | Search |
|---|---|
| Model name or number | The Google Play device list maps it to a code name: `storage.googleapis.com/play_public/supported_devices.csv` (UTF-16; convert before searching it) |
| Code name | `android_device_<maker>_<codename>` and `android_kernel_<maker>_<codename>` in repository names on GitHub and GitLab |
| Chip | `android_kernel_<maker>_<chip>`; GitHub topics such as `mt6582` or `msm8916`; "<chip> LineageOS" |
| Board name (`ro.product.board`) | In quotes, with the maker. Firmware packages and kernel configurations are often named after the board, not the model |
| Kernel version line from `/proc/version` | In quotes, with the build host name. It finds other firmware from the same factory |
| Screen or touch chip, driver names from the module list | In quotes, with the chip family: `"gslx680" mt6582` |
| Build fingerprint | In quotes: reposts and firmware lists |
| A dead link | The Wayback Machine: `archive.org/wayback/available?url=...` |
| Forum threads | `site:xdaforums.com "<codename>"`; `site:4pda.to "<model>" прошивка` (firmware) or `ядро` (kernel) |

Old devices were often sold under several names. A no-name tablet may be a rebadged model from a factory that also sold it to other brands: search the board name and the kernel's build host, not only the brand on the back.

## Where to look

Checked in December 2026. Sites come and go; when one is gone, try the Wayback Machine before giving up. Several refuse automated readers, among them XDA, 4PDA, GSMArena and Lenovo's support pages. For those, give the person the exact link and say what to look for: the date of the last build, what the last two pages of replies complain about, and which version of the maker's software it wants installed first. Work from what they paste. Until then the finding is "not checked", and the recommendation says so.

**Which device is it, and what is inside**

| Site | Good for |
|---|---|
| gsmarena.com | Mainstream models; free-text search by chip name lists siblings |
| phonedb.net | Search by processor and platform |
| devicespecifications.com, kimovil.com | Obscure and regional brands. Browser only |
| github.com/androidtrackers/certified-android-devices | Model to code name, updated daily |
| fccid.io | For devices sold in the USA: internal photos that show the chips |
| Wikipedia's lists of MediaTek and Qualcomm chips | Which chips are relatives |

**Ready systems**

| Site | Good for |
|---|---|
| `references/choose/choosing-a-system.md` | Every active project, the devices it covers, and the address of its machine-readable list |
| wiki.lineageos.org/devices | Every device LineageOS supports or supported; turn on the discontinued ones. Each page names the chip, the kernel repository and the last version |
| lineage-archive.timschumi.net, and the LineageOS and CyanogenMod collections on archive.org | Old official builds that LineageOS no longer hosts. Check the signature, see below |
| github.com/LineageOS-UL | Forks that keep very old devices alive |
| lineage.microg.org | Keeps the last build for dropped devices |
| doc.e.foundation/devices, crdroid.net | Other projects' device lists |
| The postmarketOS wiki (the project was renamed Nura in 2026; old links redirect) | Linux instead of Android, and one page per chip listing its devices |
| devices.ubuntu-touch.io | Ubuntu Touch |
| replicant.us | Samsung and Nexus from 2010 to 2013 |
| twrp.me/Devices, orangefox.download | Recoveries. A device with an official recovery usually has ROM work too |

**Forums**

| Site | Good for |
|---|---|
| xdaforums.com | The largest archive in English. Its own search needs a login; the tag pages and a web search with `site:` don't. Browser only |
| 4pda.to | Russian, and the deepest archive for MediaTek, Spreadtrum and tablet brands of the early 2010s. Attachments need a free account. Read it through a browser's translation |
| hovatek.com/forum | MediaTek and Unisoc firmware and how-tos, still active |
| needrom.com | Firmware for Chinese brands; account needed |
| chinamobiles.org, android-hilfe.de (German), forum.frandroid.com (French), htcmania.com (Spanish) | Regional devices |
| Reddit, Telegram groups | Last resort; nothing there is checked by anyone |

**Source code and closed files**

| Site | Good for |
|---|---|
| GitHub, GitLab | Device trees, kernels. Repository search works without a login; code search needs one |
| The maker's open-source page | Kernel source by model: Samsung (opensource.samsung.com), Sony (opendevices.sony.net), Xiaomi (github.com/MiCode), Motorola (github.com/MotorolaMobilityLLC), Huawei, LG, HMD, HTC, ZTE, Amazon, Lenovo, Asus |
| github.com/TheMuppets | Closed driver files, sorted by maker and code name, as LineageOS uses them |
| dumps.tadiphone.dev | Stock firmware unpacked into git repositories, by maker and code name |

If the maker never published the kernel source, the person can ask for it: the kernel is under the GPL, and Settings > About > Legal information contains the written offer. It rarely works for old devices, but it costs one e-mail.

**The maker's firmware**

| Source | Trust |
|---|---|
| The maker's own servers (Google's factory images, Samsung's through tools that fetch from Samsung, Xiaomi's through xmfirmwareupdater.com) | High |
| sammobile.com, samfw.com, mirrors.lolinet.com | High to medium |
| Hovatek, Needrom, androidfilehost and other upload sites | Medium at best. Often the only source for a no-name device |

## Judging what you find

- **The maker and the project itself come first**, then a named developer's thread with many replies, then everything else.
- **Look at the date and the last reply.** A thread that ends with "bricked my tablet" outweighs a first post that says "works".
- **"Same model" is often not the same hardware.** Makers changed screens and chips within one model name. Compare the board name, the storage layout and the chip names from the device report with what the thread says.
- **A firmware fits when its own facts fit:** the board or project name inside it, the build fingerprint, and the partition layout match the device. For MediaTek packages that is the scatter file's platform and project name.
- **A claim needs a second source** before it steers a decision that can't be undone.
- **Several siblings?** Compare them with the table in `references/choose/choosing-a-base.md`; don't take the first, the newest or the one with the same brand.
- **A ROM made for a sibling is a starting point, not something to install.** Its kernel carries the other device's wiring.

## Downloads are untrusted

- Each download goes into its own new folder under `2-research/downloads/`, with a note of where it came from.
- Compare its checksum with one published by a second, independent place. Where the project signs its builds, check the signature: LineageOS builds can be checked against LineageOS's own public key.
- Never run a program that came inside a firmware package. Many packages bundle Windows tools and drivers from who knows where. Skip password-protected archives.
- Unpack and read with your own tools. Scripts you write live outside the download's folder.
- Never write a downloaded image to the device before its facts were compared with the device's own (see above), and never before the backup.

## Write it down

`2-research/sources.md` gets one line per source: link, what it gave, the date, and whether a download still worked. `2-research/hardware.md` collects what is known about the device's parts. Both are what makes the next session, or the next person with this model, start where you stopped.

End the research with a short answer to the six questions, each marked as found, not found, or could not be checked. That list is what `references/choose/routes.md` needs.
