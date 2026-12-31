# The computer: adb, and seeing the device

Read this at stage 2, and whenever the computer stops seeing the device. Facts checked in December 2026.

- [Look first](#look-first)
- [What adb is, for the person](#what-adb-is-for-the-person)
- [Installing it](#installing-it)
- [Without a package manager](#without-a-package-manager)
- [Windows: drivers](#windows-drivers)
- [Linux: permissions](#linux-permissions)
- [The computer may ask first](#the-computer-may-ask-first)
- [What the computer sees](#what-the-computer-sees)
- [When the device isn't seen](#when-the-device-isnt-seen)
- [When it goes silent](#when-it-goes-silent)

## Look first

```sh
adb version
```

If that answers, adb is here. If it says "not found", find out which computer this is and what it can install with, then go to [Installing it](#installing-it). You usually know the system already; otherwise `uname -s` tells on macOS and Linux, and on Windows `winget --version` tells whether winget is there.

With Python 3.9 or newer, one script does the whole check, and also looks at the USB ports:

```sh
python3 scripts/doctor.py
```

It changes nothing. It says which system this is, whether `adb` and `fastboot` are here, which installers the computer has, what is on USB, and what to do next. `--json` gives the same for a program. On Windows the command is `py scripts/doctor.py`.

**Python is a help, not a condition.** Never install it just to get adb. If it is missing, install adb first by the table below, and go on by hand: every reference page has the plain commands. Before the backup, offer Python once, because the checked copy is much safer with it: `winget install -e --id Python.Python.3.13` on Windows, the package manager elsewhere.

## A computer from work or school

Ask whether they may install tools and attach a phone there. If not, or if they don't know, use a private computer: the backup holds the device's identity, and it shouldn't lie on a machine someone else manages. Never get around a message that the organisation blocked something.

## What adb is, for the person

Say it before installing anything:

> To talk to your device over the cable I need one small program from Google, called adb. It is the standard tool for this and it's free. It isn't on this computer yet. I would install it with [Homebrew / winget / your system's package manager], which takes a minute. Is that OK?

If they ask what else will come, `references/start/tools.md` has the whole list. Install nothing without a yes. Don't install a package manager just for this; use the folder method below instead.

## Installing it

Two ways to a yes: you install it, or the person does and you wait. Ask which they prefer:

> Shall I install it now with the command below, or would you rather run it yourself?

Use what the computer already has, first match from the top.

| System | Has | Command |
|---|---|---|
| Windows 10, 11 | winget, part of Windows | `winget install -e --id Google.PlatformTools` |
| Windows | Scoop, or Chocolatey | `scoop install adb`, or `choco install adb` |
| macOS | Homebrew | `brew install --cask android-platform-tools` |
| macOS | MacPorts | `sudo port install android-platform-tools` |
| Debian, Ubuntu, Mint | apt | `sudo apt install adb fastboot` |
| Fedora | dnf | `sudo dnf install android-tools` |
| Arch, Manjaro | pacman | `sudo pacman -S android-tools` |
| openSUSE | zypper | `sudo zypper install android-tools` |
| NixOS | nix | `nix-shell -p android-tools` |
| Any | None of these, or no administrator rights | [Google's zip with curl](#without-a-package-manager) |

`sudo` asks for the person's password. They type it; you never ask for it in the chat. If your shell can't show a password prompt, give them the one command to run in their own terminal.

Open a new terminal after installing on Windows, or the program isn't found yet. Then look again.

Distribution packages can be several versions behind Google's. For old devices that doesn't matter.

## Without a package manager

Google offers the same tools as a zip, from its own server. `curl` is part of macOS, of Windows 10 and 11, and of nearly every Linux, so this works everywhere and needs neither Python nor administrator rights. Take the file for this system:

| System | File |
|---|---|
| Windows | `https://dl.google.com/android/repository/platform-tools-latest-windows.zip` |
| macOS | `https://dl.google.com/android/repository/platform-tools-latest-darwin.zip` |
| Linux, 64-bit Intel or AMD | `https://dl.google.com/android/repository/platform-tools-latest-linux.zip` |

Make a folder `tools` in the revival folder (`android-revival` on the desktop, or in the home folder when the desktop syncs to a cloud, as OneDrive does on many Windows computers), go into it, and fetch:

```sh
curl -fL -o platform-tools.zip https://dl.google.com/android/repository/platform-tools-latest-darwin.zip
```

On Windows write `curl.exe`, because plain `curl` means something else in the older PowerShell. Unpack with `tar`, which Windows and macOS have; on Linux use `unzip platform-tools.zip`:

```sh
tar -xf platform-tools.zip
```

The program is now `tools/platform-tools/adb`, on Windows `adb.exe`. The scripts find it there by themselves; `--adb PATH` names another place. Check it:

```sh
./platform-tools/adb version
```

The download page names no checksums. Google's package list, `dl.google.com/android/repository/repository2-3.xml`, has a SHA-1 for each numbered version, not for the `latest` links. In practice the address is the check: take them only from `dl.google.com`, never from a firmware site or a "driver pack". The official page is `developer.android.com/tools/releases/platform-tools`.

Google's Linux zip doesn't run on ARM computers such as a Raspberry Pi. Use the distribution's package there.

## Windows: drivers

Windows needs a driver before adb can talk to most devices. macOS needs nothing. Linux needs no driver, but sometimes a permission; see the next section.

- Often Windows fetches one by itself after the device is plugged in with USB debugging on. Wait a minute and look again.
- Otherwise the maker's own driver is the right one. Google lists the makers' pages at `developer.android.com/studio/run/oem-usb`. For Google's own devices it is the Google USB Driver, `developer.android.com/studio/run/win-usb`. Amazon has its own for Fire tablets.
- In Device Manager the device then sits under "Android Device" or "Portable Devices". An entry with a yellow mark under "Other devices" means the driver is missing.
- Installing a driver by hand needs administrator rights, even though adb itself doesn't. Say so before they start on a locked-down computer. If Windows doesn't fetch one by itself there, the answer is another computer.
- The bootloader mode usually needs the same driver chosen once more, because the device shows up under another number there.
- Take drivers from the maker or from Google. "Universal driver" downloads from elsewhere are a common way to get malware.

`doctor.py` lists devices that Windows sees but has no working driver for.

## Linux: permissions

`adb devices` saying `no permissions` means the user may not open the USB device.

- On systems with systemd 258 or newer, adb and fastboot devices are opened for the logged-in user automatically. `systemctl --version` shows the version.
- On older ones, the distribution's adb package usually brings the rules (`android-udev-rules` or `android-sdk-platform-tools-common`). After installing, unplug and replug the device.
- Some distributions want the user in a group, `plugdev` or `adbusers`: `sudo usermod -aG plugdev $LOGNAME`, then log out and in.
- Don't run adb as root to get around it. Files it creates then belong to root, and the next run without root fails in new ways.

## The computer may ask first

Some computers let a new USB device in only after a question of their own. It comes before the device's question, and without it the device charges while the computer can say nothing about it: `doctor.py` calls that `not-opened`.

| Computer | What happens | What the person does |
|---|---|---|
| Mac laptop with an Apple chip | "Allow accessory to connect?", for each new device, and only while the Mac is unlocked | Clicks Allow. The setting is in System Settings > Privacy & Security > Accessories. On a Mac managed by a company the administrator may have fixed it |
| Linux with GNOME and USBGuard | A device plugged in while the screen is locked is kept out, and a notice says so | Unlocks the computer, unplugs and replugs |
| Windows | No question. It may need a driver, see above; a company's rules can block phones altogether | Waits for the driver. A company's block isn't to be worked around |

After Allow on the computer, unplug the cable and plug it back in: the device often shows its own question only then.

The serial number is not needed for any of this. `doctor.py` shows its last three characters, enough to tell two devices apart, and every script takes those as `--serial`. For a plain `adb -s` command with several devices attached, `--show-serial` prints the whole one; keep that out of chats and notes.

## What the computer sees

`doctor.py` ends with a state and the next step. `--wait 300` makes it look again every two seconds for five minutes, which suits the time the person spends in the device's settings.

| State | Meaning | Next |
|---|---|---|
| `no-adb` | The tool is missing | Install it, above |
| `nothing` | Nothing on USB looks like a phone or tablet: cable, port, or the device is off or empty | [Below](#when-the-device-isnt-seen) |
| `debugging-off` | A phone-like device is on USB, but it doesn't offer debugging | `references/start/usb-debugging.md` |
| `not-opened` | The device is plugged in, but this computer hasn't connected to it yet | [The computer's own question](#the-computer-may-ask-first), then replug |
| `not-listed` | The device offers debugging, but adb doesn't list it | [When it goes silent](#when-it-goes-silent) |
| `driver-missing` | Windows sees the device and has no working driver for it | [Windows: drivers](#windows-drivers) |
| `unauthorized` | Debugging is on, but the question on the device's screen wasn't answered | The person unlocks the screen and taps Allow, with "Always allow from this computer" ticked |
| `ready` | The device answers. The report names its maker and model and the next two commands | Go on |
| `offline` | Connected but not answering | Wait a few seconds; `adb kill-server`, then `adb devices`; replug |
| `no-permissions` | Linux: this user may not open the USB device | [Linux: permissions](#linux-permissions) |
| `recovery`, `sideload` | The device is in its recovery system | Fine for some steps; `adb reboot` returns to Android |
| `bootloader` | Listed by `fastboot devices`: the device is in its bootloader | `fastboot reboot` returns to Android |
| `service-mode` | The device is in a chip's factory mode, usually because it can't start | `references/research/which-chip.md` |
| `several` | More than one device | Unplug the others. From here on every command names the serial: `adb -s SERIAL …` |

How sure it is about a device without debugging depends on the system. On macOS and Linux it reads which functions the device offers. On Windows it sees less, and a disk or a dock from a phone maker can look like "maybe the device".

## When the device isn't seen

**Has it been in a drawer for months? Then it is probably empty.** An hour on a wall charger comes before everything below; `references/start/when-it-doesnt-start.md` has the reasons. An empty device can show nothing at all and stay off USB completely.

Otherwise in this order; each takes a minute.

1. **The cable.** Many cables only charge. Try the one that came with a phone, or one that is known to carry data.
2. **The port.** Directly into the computer, not through a hub, a dock or a keyboard. Try another port.
3. **The screen.** Unlock it. The authorisation question doesn't show on a locked screen.
4. **The USB mode.** Pull down the notification bar on the device, tap the USB entry, choose "File transfer" (MTP). Some devices hide adb in "charging only" mode.
5. **The maker's extras.** Xiaomi needs "USB debugging (Security settings)" as well, and a restart. Recent Samsung software has "Auto Blocker", on by default, which blocks commands over USB: Settings > Security and privacy > Auto Blocker. Huawei has "Allow ADB debugging in charge only mode".
6. **A stale connection.** `adb kill-server`, replug, `adb devices`.
7. **A Mac that missed the device coming back** after a restart: replug, or switch the port. The Mac may also ask its question again for each new mode of the device.
8. **Only one program may talk to the device.** Close phone-manager apps from the maker, Android Studio, and other terminals running adb.

If the device charges but no computer ever lists it on USB, with several cables, its USB data lines may be broken. That is a hardware repair, and for this skill a stop.

A phone maker's number on USB can hint at the model before debugging is on: a web search for the two numbers that `doctor.py` shows often names it. It is a hint for giving the right menu path, not a proof of the model.

## When it goes silent

Old devices sometimes stop answering in the middle of a long copy. The computer still lists them on USB, adb doesn't, and nothing is broken.

1. Wait ten seconds and look again.
2. `adb kill-server`, then `adb devices`.
3. Unplug the cable and plug it back in.

Without "Always allow from this computer", steps 2 and 3 bring the question on the device's screen back, so someone has to be there. Copies that run long go in small pieces that continue where they stopped; the scripts here do. And never trust a check that only counts what arrived: a copy that broke off can still say "nothing missing" when the list it is compared with was cut short too.
