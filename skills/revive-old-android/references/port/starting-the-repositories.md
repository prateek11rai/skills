# Starting the two repositories

Read this on the first day of a port. Publishing them comes at the end: `references/finish/repositories.md`.

- [Where the work goes](#where-the-work-goes)
- [Names and branches](#names-and-branches)
- [Start with the starter files](#start-with-the-starter-files)

## Where the work goes

First rule that applies:

1. What the person says now.
2. A standing rule of theirs that you were given, for example "all my repositories live in `~/code/OWNER`". Follow it exactly, also for forks, and say that you do.
3. Otherwise `3-work/` in the device folder, next to the backup.

If the repositories live elsewhere, write their paths into the device folder's `status.md`, so the next session finds them. The backup never moves into a repository.

## Names and branches

```sh
python3 scripts/repos.py names DEVICE_FOLDER --android 8.1 --system lineage-15.1
```

| | Kernel | Device |
|---|---|---|
| Name | `android_kernel_MAKER_CODENAME` | `android_device_MAKER_CODENAME` |
| Holds | The kernel, a fork of the sibling's with its history | Scripts to build, install, restore and test; settings; documents |
| Default branch | The Android version: `android-8.1` | The system and its version: `lineage-15.1` |

These are the names LineageOS uses, so people and searches find them. A device that needs no kernel changes has only the device repository. A later Android gets a new branch, and the default moves to it when it works.

If Git is on the computer, use it from the first day; the person needn't know. If it isn't, say what it is for and offer it, and otherwise keep dated copies.

```sh
git init -b lineage-15.1 DEVICE_FOLDER/3-work/android_device_MAKER_CODENAME
```

```sh
git clone SIBLING_KERNEL_URL DEVICE_FOLDER/3-work/android_kernel_MAKER_CODENAME
```

```sh
git -C DEVICE_FOLDER/3-work/android_kernel_MAKER_CODENAME switch -c android-8.1
```

On macOS and Windows a kernel clone shows a few files as changed right away, because their names differ only in capital letters. Never commit those.

## Start with the starter files

Both repositories get theirs on the first day, `--role device` and `--role kernel`:

```sh
python3 scripts/repos.py start DEVICE_FOLDER REPO --role device --android 8.1 --system lineage-15.1
```

Files that are there already stay as they are. What it brings:

```text
android_device_MAKER_CODENAME        android_kernel_MAKER_CODENAME
├── README.md    front page          ├── .github/README.md   front page
├── AGENTS.md    guide for agents    ├── AGENTS.md
├── docs/        six pages           └── tools/CODENAME/
├── install/     backup and way back     ├── check.py        values against the original
├── kernel/      which commit            └── values.json     battery first
├── rom/         makes the system
├── tests/       the test bed
└── revival.json the card
```

- **The first line of both front pages names this skill** and how to install it. Tell the person that it is there and why: whoever finds the port can do the same with their own device. It stays the first line when the page is rewritten.
- The kernel's own `README` stays untouched; GitHub shows `.github/README.md` first.
- Replace each `TODO` when the fact is known, and take the state of each part from the device folder's `status.md`.
- Give every part that starts to work a check in `tests/`, and every value taken from the original kernel a row in `values.json`, in the same commit.

In the device repository, write the card and renew it when the state changes:

```sh
python3 scripts/repos.py card DEVICE_FOLDER REPO --android 8.1 --system lineage-15.1 --state boots
```
