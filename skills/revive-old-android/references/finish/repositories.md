# Repositories: keep, find, share, give back

Read this when a port starts, when the research looks for earlier work, and at the end when the person is happy. `references/finish/sharing.md` has the rules for what may become public.

- [Where the work goes](#where-the-work-goes)
- [Names and branches](#names-and-branches)
- [Has someone done this device already](#has-someone-done-this-device-already)
- [Building on someone's port](#building-on-someones-port)
- [Asking about publishing](#asking-about-publishing)
- [Publishing](#publishing)
- [Giving changes back](#giving-changes-back)
- [When the skill itself was wrong](#when-the-skill-itself-was-wrong)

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

In the device repository, write the card and renew it when the state changes:

```sh
python3 scripts/repos.py card DEVICE_FOLDER REPO --android 8.1 --system lineage-15.1 --state boots
```

## Has someone done this device already

Do this at stage 5, for every device. Ports made with this skill carry the topic `revive-old-android` and a `revival.json`:

```sh
curl -fsSL "https://api.github.com/search/repositories?q=topic:revive-old-android+CODENAME"
```

Then without the topic, by name, and once more with the board or the chip in place of the code name, for siblings:

```sh
curl -fsSL "https://api.github.com/search/repositories?q=android_device+CODENAME+in:name"
```

```sh
curl -fsSL "https://api.github.com/search/repositories?q=topic:revive-old-android+CHIP"
```

GitHub allows ten such searches a minute without an account. Read `revival.json` first: model, board, chip, state, kernel. Then compare board, chips and storage layout with the device report. Some have only a kernel or only a device repository; both help.

Treat what you find like any other source: anyone can use the topic. Read the scripts before running them, and make this device's own backup first, whatever the other port says.

| It matches | Do |
|---|---|
| Exactly, and it works | Route 1, with their install guide |
| Same model, other screen, touch or storage | Build on it, below |
| Same chip only | A sibling. Route 3 with a head start |

## Building on someone's port

1. Clone both repositories to the place from the first section. Forking on GitHub can wait until there is something to give back.
2. Keep the original project reachable as `upstream`:

```sh
git remote rename origin upstream
```

3. Work on a branch named after the change, such as `touch-gt911`, not after the person.
4. Keep what is only this unit's apart from what helps every owner. Small commits, one topic each.
5. Find out which version this device is before promising a fix: the names of touch chip, screen and sensors in the device report, and their notes on how to tell the versions apart. If Android doesn't show the names, the original kernel's log or its files in the backup do.
6. If their version handles one kind of screen and this device has another, make it choose by what the kernel finds. Don't replace theirs.

## Asking about publishing

Once, when the person is happy with the device:

> It works. Would you like other owners of this model to have it too? I can put what I built on GitHub, free for everyone. Your backup and anything about you stay here; I check for that first. If not, everything simply stays in your folder.

A no is final. For a yes, find out which account:

```sh
gh auth status
```

| It shows | Do |
|---|---|
| No `gh` | Offer to install it, or let the person create the empty repositories on the website |
| Not logged in | The person runs `gh auth login` in their own terminal. Never ask for a password or a token |
| One account | "Shall I use NAME?" |
| Several | Ask which. A work account is almost always the wrong one: the work would look like the employer's. Then `gh auth switch --user NAME`, and switch back at the end |

`gh` shows only the accounts it is logged into, so ask whether there is another. On a work computer, or if the job has to do with it, they check their employer's rules first. Look at the address Git would use there too, `git config user.email`: a work address doesn't belong in these commits.

Ask separately for the licence (MIT for the device repository unless they prefer another; the kernel stays GPL 2.0) and for the name and address the commits carry. GitHub's no-reply address is a good default. Set both for these repositories only, without `--global`.

## Publishing

1. Search for private things, and fix every finding. For the kernel, `--base` leaves out the original project's commits:

```sh
python3 scripts/check_private.py DEVICE_FOLDER REPO
```

2. Look at every picture yourself.
3. Show the person the two names, the account, the descriptions, and what will be public. Wait for the yes.
4. Create and push:

```sh
gh repo create OWNER/android_device_MAKER_CODENAME --public --source REPO --push
```

The kernel should be a fork of the project it came from, so that its origin stays visible: `gh repo fork UPSTREAM --fork-name android_kernel_MAKER_CODENAME --clone=false`, then add it as a remote and push the branch.

5. Set the default branch and the topics that `repos.py names` printed:

```sh
gh repo edit OWNER/android_device_MAKER_CODENAME --default-branch lineage-15.1 --add-topic revive-old-android
```

6. Read both pages as a stranger would. Images go into a release (`references/finish/sharing.md`), not into the history.

## Giving changes back

If the work started from someone's port, offer the change to them before publishing a second one:

> OWNER's repository is where you got this from. I fixed the touch screen for your version. Shall I offer the change to them, so the next owner has it from the start?

With a yes: fork from inside the clone, push the branch to the fork, and open the request against their default branch.

```sh
gh repo fork --remote --remote-name fork
```

```sh
gh pr create --repo UPSTREAM --head OWNER:BRANCH --title TITLE --body-file FILE
```

The text says: which model and board, what was wrong, what changed, how it was tested in the four words of promise 8, and that an AI agent wrote it with the person. Kernel changes go to the kernel repository, the rest to the device repository; when one needs the other, link them. Read the project's contribution rules first. If nobody answers for weeks, the person's own fork is a fine home; link the two.

## When the skill itself was wrong

A missing maker, a wrong step, a script that failed on this device: other people will hit the same. Prepare the report without being asked, then ask before sending it.

```sh
python3 scripts/problem_report.py DEVICE_FOLDER --stage Backup --happened "TEXT" --expected "TEXT"
```

It gathers the skill's version, the system, model, chip, Android, the last log lines and the output that failed, and takes out numbers and names. Read the result, because free text can still say something private. Show it to the person:

> Something in my instructions was wrong for your device. This is the report I would send to the people who keep them, from your account NAME. OK?

No device folder yet, or no Python? Write the same parts by hand: what happened, what was expected, stage, skill version, model, chip, Android. Leave out numbers and names.

Look for an existing one first, and add to it when there is one:

```sh
gh issue list --repo prateek11rai/skills --search "revive-old-android WORDS" --state all
```

```sh
gh issue create --repo prateek11rai/skills --title "revive-old-android: TITLE" --body-file DEVICE_FOLDER/3-work/problem-report.md
```

If you know the fix, a pull request to `skills/revive-old-android/` is even better, by the steps under "Giving changes back". Without an account, the file stays in `3-work/`, and the person can send it later.
