# The backup

A copy of the device's own software, made before anything is written. It is the way back, the reference for every later comparison, and the only place where this one device's identity numbers exist. Read this before stage 7.

- [What it is and isn't](#what-it-is-and-isnt)
- [Where it lives](#where-it-lives)
- [What to copy](#what-to-copy)
- [Ways to read the storage](#ways-to-read-the-storage), with [the copy script](#the-copy-script)
- [No root, but the system can be read](#no-root-but-the-system-can-be-read)
- [Checking the copy](#checking-the-copy)
- [The second copy](#the-second-copy)
- [When no full copy can be made](#when-no-full-copy-can-be-made)

## What it is and isn't

It is the firmware: bootloader, kernel, recovery, the Android system, the radio's software, and the small areas that hold this device's IMEI, radio calibration and hardware addresses.

It is not a backup of photos, chats or app data. The person copies those off themselves before the work starts. Say this in words they can't misread: "the copy I make is of the device's software, not of your pictures".

A whole-storage image does contain their files as well, simply because it contains everything. That makes it private twice over.

## Where it lives

`scripts/device_folder.py create --brand BRAND --model MODEL` makes the folder and prints where it is.

It goes on the desktop, in `android-revival/<brand>-<model>/`, so the person can see it and won't lose it in a temporary or downloads folder that gets cleaned. One exception: if the desktop is synced to a cloud service (iCloud Desktop on a Mac, OneDrive on Windows), the script puts the folder in the home folder instead and says so. A backup with the device's IMEI and the person's files must not upload itself to anyone's cloud. Tell the person where it ended up.

```
android-revival/
├── tools/                 adb, if it had to be downloaded
└── <brand>-<model>/
    ├── README.txt         what this folder is, and what never to delete or share
    ├── log.md             every step that changed the device, with date and time
    ├── status.md          what works, and how it was checked
    ├── 1-original/        the device as it was. Never changed after the backup
    │   ├── report/        what the device said about itself
    │   ├── partitions/    its software, area by area, or one image of the whole storage
    │   ├── private/       areas that identify this one device: IMEI, calibration, keys
    │   ├── manifest.json  every file: size, checksum, how it was checked
    │   └── SHA256SUMS
    ├── 2-research/        what was found online
    │   ├── sources.md     every link, what it gave, when it was read
    │   ├── hardware.md    chips, pins, voltages: what the device has
    │   └── downloads/     firmware, sources, other people's builds, each in its own folder
    ├── 3-work/            where a port is made: kernel and device files, builds
    └── 4-installed/       what was written to the device, by date, with checksums
```

Check the free space first: a whole-storage copy needs as much as the device has, 8 to 64 GB for most old ones. The script prints what is free.

When the backup is complete and checked, `scripts/device_folder.py seal DEVICE_FOLDER` makes `1-original/` read-only.

## What to copy

Best is **one image of the whole storage** (`mmcblk0` on most devices), plus the storage chip's two small boot areas (`mmcblk0boot0`, `mmcblk0boot1`) where they exist; MediaTek keeps its first bootloader there. With that, any area can be cut out later, and nothing was forgotten.

When the whole storage is too large or can't be read in one piece, copy **every partition except the user's data and cache**, and note the partition table.

Whatever the names on this device, make sure these are in the copy:

| Kind | Typical names | Why |
|---|---|---|
| Start-up chain | `preloader`, `lk`, `uboot`, `aboot`, `sbl1`, `tz`, `rpm`, `bootloader`, `sboot` | To know what was there. Normally never written back |
| Kernel and recovery | `boot`, `bootimg`, `recovery` | The way back, and the reference for a port |
| System | `system`, `android`, `vendor`, `product`, `super` | The way back, and the source of driver files |
| **Identity** | MediaTek: `nvram`, `nvdata`, `pro_info`, `protect_f`, `protect_s`, `seccfg`. Qualcomm: `modemst1`, `modemst2`, `fsg`, `fsc`, `persist`. Samsung: `efs`, `sec_efs`, `param` | IMEI, radio calibration, Wi-Fi and Bluetooth addresses, SIM lock. **They exist nowhere else.** No firmware download contains them |
| Start-up pictures | `logo`, `splash` | Small, and easy to forget |
| Partition table | The first sectors, GPT or MBR, and on MediaTek the scatter layout | To prove later writes hit the right place |

Identity areas go into `1-original/private/`. They are never opened for writing during the work; a new system that needs their content gets a copy.

## Ways to read the storage

Find out which of these is open **before** the person decides on a route, because it belongs into the recommendation: "a full copy is possible" and "a full copy needs the lock opened first, which erases" are different offers. Finding out only reads.

Try them in this order. The first that works is enough.

| Situation | Way | Notes |
|---|---|---|
| The device is rooted, or `adb root` works (a `userdebug` or `eng` build) | `scripts/copy_partitions.py`, see [below](#the-copy-script) | Reads through adb and checks every copy |
| A recovery with adb exists for this exact model and the bootloader can start it from memory without writing it (`fastboot boot recovery.img`) | Start it, then the same script | Nothing is written. The maker's own recovery rarely has adb, or only accepts update files, so look at `adb devices` there before counting on it. Most bootloaders allow this only when unlocked, and unlocking erases the user's data, which is acceptable here because that data is not part of this backup |
| Android 4.x from the maker, signed with test keys (`ro.build.tags=test-keys`) | A small app signed with the public platform test key from Android's source runs as the `system` user, and that user may read the storage device | This is how the tablet behind this skill was copied, without root and without any button. It depends on the maker having used the test keys, and on an Android without enforcing SELinux |
| The chip has a service mode that reads storage without Android | The chip family's tool, see `references/research/which-chip.md` | Works on a device that doesn't even start. The mode may need a button held at power-on: plan that for a moment when the person is at the device anyway |
| None of these | See [below](#when-no-full-copy-can-be-made) | |

### The copy script

Look first; this copies nothing and shows every area, its size and where its copy would go:

```sh
python3 scripts/copy_partitions.py --out DEVICE_FOLDER/1-original --list --adb-root
```

Then the same without `--list`. How it gets root is your choice, and it takes none by itself:

| Option | For | Mind |
|---|---|---|
| none | adb already runs as root: a recovery, or after `adb root` | |
| `--adb-root` | `userdebug` and `eng` builds | adb on the device stays root until its next restart |
| `--su` | A rooted device with a `su` program | The device may ask on its screen once. Do it while they are at the device |

What it copies: every named area except the person's data and the cache, the storage chip's two boot areas, and the first megabyte of the storage. `--whole` takes one image of the whole storage instead, `--with-data` adds the person's areas, `--only boot,recovery` picks. Identity areas and anything with the person's data land in `private/`.

Each copy is checked before it gets its final name: the size must be exact, and the checksum must equal one taken on the device. Where the device has no checksum program, a second read must give the same content, which catches a transfer fault but not a read that is wrong the same way twice; the manifest says which check each file had. A run that was interrupted is simply started again.

Android before 5 can't carry binary data over `adb shell`. If adb itself is root there, the script pulls whole device files. If root comes only from `su`, it needs `--via-device-storage`: each area passes through one temporary file on the device's shared storage. That is the only mode that writes anything on the device, so ask the person first, and make sure the storage has room for the largest area.

It doesn't handle raw flash without a storage controller (`/proc/mtd`, devices from before about 2012).

Things that went wrong before:

- **A copy made while Android runs is not a clean copy of the apps-and-settings area.** Files written at that moment come out damaged. Restoring such a copy gave a system that hung at start until that area was emptied, like after a factory reset. Firmware areas, which nothing writes to, are fine. Tell the person that after going back the device starts as if it were new.
- **Old `adb shell` damages binary data** by rewriting line endings, and `adb exec-out` doesn't exist before Android 5. The script picks a method that is safe for the device; by hand, use `adb pull` or a copy through a file.
- **Android's own `dd` on old versions** lacks options and hides nothing useful. Read its messages; don't send them to nowhere.
- **USB drops during long copies**, especially on a Mac. A copy has to continue where it stopped and be checked afterwards, not started again in hope.
- **Service modes can erase as easily as read.** The first command in such a mode is always a read. Never choose "format" in a maker's flashing tool.
- **Keep the battery above half.** Some service modes don't charge the device while they run.

## No root, but the system can be read

A normal phone lets any program read most of the maker's system files, though not the storage below them. Copying those files is worth the ten minutes: they hold the driver files a port needs, and no download has to be trusted for them.

```sh
python3 scripts/copy_system_files.py --out DEVICE_FOLDER/1-original
```

It fetches every readable file, compares each with a checksum taken on the device, packs them into pieces, waits when the cable drops, and goes on where it stopped when it is started again. On a real phone with Android 6 this way of copying took seven minutes for 2.3 GB.

**It is not a backup, and must never be called one.** The kernel, the bootloader, the recovery and the IMEI aren't in it, and it can't bring a device back. Don't seal the folder for it. Tell the person: "I have a copy of the readable system files. It helps later work, but it can't restore your phone."

If it says that this Android can't list its files, `adb pull /system FOLDER` is the way by hand. Compare the number and the sizes afterwards with `adb shell ls -lR /system`, because old adb reports success for everything.

By hand, two limits of old devices cut copies short without a word: adb on Android 6 and older breaks when a command is longer than about 4,000 characters, and the device's own `tar` may drop everything after the first name of 100 characters or more.

## Checking the copy

A backup that was never checked is a hope. Before the first write, all of these hold:

1. **Size.** Each file is exactly as large as the device says the area is (`/proc/partitions` counts in units of 1024 bytes; `/sys/block/NAME/size` in units of 512).
2. **Content.** A checksum taken on the device equals the one of the file, where the device has `sha256sum` or `md5sum`. Where it has neither, read the area a second time and compare the two reads. For the small firmware areas, a third read costs seconds.
3. **Sense.** The boot image starts with `ANDROID!` (on MediaTek after a 512-byte header on its parts, on Samsung and others in their own formats). The partition table found in the image names the same areas at the same places as the device does. A system image can be opened as a file system.
4. **Match.** If the maker's firmware for the same build was found, its `boot` and `system` equal the copied ones, or differ only where expected.
5. **Record.** `manifest.json` and `SHA256SUMS` are written, and `1-original/` is sealed.

Only then tell the person: "The copy is made and checked."

## The second copy

One copy on one disk is one accident away from none. Before the first write, a second copy exists somewhere else: an external disk, a USB stick, another computer.

Not a cloud drive, unless the person packs it into an encrypted archive first and understands what is in it. Not a chat, not an e-mail, never a forum post or a public repository: the identity areas let someone else pretend to be this device.

## When no full copy can be made

Be exact about what is missing, because it decides what may be written later.

| What you have | What it allows |
|---|---|
| Everything, checked | Any route |
| Firmware areas, but not the identity areas | Routes that never write near the identity areas. The maker's firmware plus your copy is the way back for `boot`, `recovery` and `system` |
| The readable system files, copied without root | Nothing may be written because of them. They are a reference and a source of driver files, so read the next two rows for what else is there |
| Only the maker's firmware from a download, no copy from the device | The same, weaker: it must be proven to belong to this hardware version first (`references/research/what-exists.md`). The identity areas are unprotected, so nothing that formats, repartitions or "flashes all" is allowed |
| Nothing: no copy, no firmware | Route 5 in `references/choose/routes.md`; route 4 only if it starts from a memory card and writes nothing inside |

Say which of these the person is in before they agree to go on.
