# When the lock is closed

Read this when the maker's unlock service is gone, refuses, or says nothing about this model. A closed lock is a task with a list, not an answer. Never tell the person "it can't be unlocked". Say how far the list is worked through, and what comes next.

- [Three things to say, and one never](#three-things-to-say-and-one-never)
- [The list](#the-list)
- [A service that has closed](#a-service-that-has-closed)
- [What works while the lock is closed](#what-works-while-the-lock-is-closed)
- [Where the search ends](#where-the-search-ends)
- [Keeping it open](#keeping-it-open)

## Three things to say, and one never

| True now | Say |
|---|---|
| The device, its bootloader or its owner's rules open it | "It opens like this, and it erases everything" |
| Points of the list are left | "It isn't open yet. Next I check [the next point]" |
| Every point was checked | "Nothing the maker or the chip offers opens it today, [date]. This would change it: [the missing thing]. Until then I can do this for you: [an offer]" |

Never: "it can't be unlocked". You know what you checked, not what exists.

## The list

Work through all of it. Note each point in `2-research/decision.md` as open, closed because …, or not checked.

| # | Look at | How |
|---|---|---|
| 1 | Is it locked at all? | Ask the bootloader itself (`references/protect/bootloader.md`, "Reading the lock"). Many devices from before 2015 and most no-name ones aren't. A guide saying "unlock first" proves nothing about this unit |
| 2 | Why does the switch not move? | "OEM unlocking" can be missing or grey until the device was online, had a SIM, or has waited some days. That is a waiting time, not a no |
| 3 | Which variant is it exactly? | Region, carrier and model number decide. A sister model that opens says that the way exists, not that it works here |
| 4 | Did it open with other software? | Some makers added or removed the switch with an update. Read the maker's notes and LineageOS's page for the versions. Going back a version can be blocked for good, or end in a device that doesn't start: only official firmware, only when the maker's own notes allow it |
| 5 | Does a code exist already? | A code belongs to one device and stays valid. The person's old e-mails, or the previous owner's, with the maker's name and "unlock" as search words |
| 6 | Did the service move? | The maker's new site, the company that took over the brand, the maker's support form, its notice about the closing, with the date |
| 7 | What did the old page say? | An archive, see below |
| 8 | Does the chip answer openly? | The chip's service mode (`references/research/which-chip.md`). Old MediaTek devices often have no secure boot, and then there is no lock to pass. It counts when the device answers by itself; a mode that asks for signed files is closed on purpose |
| 9 | Has someone with this exact model done it, by a way the maker offered? | The model's forum, LineageOS's wiki, also pages for devices it no longer builds for |
| 10 | Did anyone ask? | A short, polite message to the maker's support: own device, long out of support, model, proof of purchase. The person sends it. An answer in writing settles the point |

A subagent can take points 4, 6, 7 and 9, each with the model number, region and today's date.

## A service that has closed

Look the closed page up in an archive, with its old address:

```sh
curl -fsSL "https://archive.org/wayback/available?url=MAKERS_OLD_ADDRESS&timestamp=2020"
```

Copies from the years when the device was sold say most. What an archive can give, and what it can't:

| How the service worked | What an archive still gives |
|---|---|
| A command or a switch, no code | Everything: the steps, and which models |
| A tool that works without the maker's server | The tool, when the maker published it and its checksum is confirmed by a second source |
| A code worked out by the maker's server from the device's number | The steps and the model list, not the code. The code needs the server, or one that was saved |
| A tool that asks the maker's server | The conditions. It stays silent while the server is off |

Pages that were opened on 30 December 2026. Put `https://web.archive.org/web/DATE/` in front of an old address:

| Maker | What there is | What it still does |
|---|---|---|
| HTC | `www.htcdev.com/bootloader`, copies from 2011 to December 2026; the site says it ends on 31 December 2026 and names no successor, only HTC's support | The code came as a file, `Unlock_code.bin`, by e-mail. Without the site a new one can't be made. **While the site answers, get the code first and do everything else later.** A saved file should go on working on its own device, because the device checks it, not the site; HTC doesn't say so anywhere we looked |
| HTC, built for Google | Nexus 9: LineageOS's page unlocks it with `fastboot oem unlock` | Never needed HTC's site |
| LG | `developer.lge.com/resource/mobile/RetrieveBootloader.dev`, copies from 2017 on; date `20211207051100` with `?categoryId=CTULRS0702` has the steps | Steps and conditions. The key, `unlock.bin`, came by e-mail; LG makes no new ones since 2022 |
| Huawei | `emui.huawei.com/en/plugin.php?id=unlock&mod=detail`, date `20151104115250` | Only the agreement. The code page led to an advert from 2016 on |
| Sony | `developer.sony.com`, "Unlock bootloader" | Nothing closed: the page still gives codes. Read "Rooting status" in the service menu first |
| Lenovo, ZUK | `www.zui.com/iunlock`, copies from 2019 to October 2026 | The file `sn.img` comes from Lenovo's server. Try the live page first |
| Motorola | `motorola-global-portal.custhelp.com/app/standalone/bootloader/unlock-your-device-a`, date `20230203090926` | Steps and model list. The live page refuses programs; the person opens it in a browser |
| Xiaomi | `en.miui.com/unlock/`, date `20180903074452` | Conditions of that time. The tool needs Xiaomi's server, which still runs |

For Asus, Oppo, Vivo, Nokia, OnePlus and Amazon nothing was confirmed: search yourself, and note what you find.

LineageOS's page for the exact model is the quickest check of all: it says how that model opens, or that its maker offers no way. It keeps pages for devices it no longer builds for, at `https://wiki.lineageos.org/devices/CODENAME/install/`.

## What works while the lock is closed

- **A system beside the maker's own.** From Android 11, Developer options may have "DSU Loader". It starts one of Google's test systems from a spare area and goes back at the next restart. It takes images signed by Google or the maker, and starts them with a closed lock only if the maker put Google's key into the device. A test of an hour, good for finding out what a newer Android would do here; not a system to live in. It wants about 10 GB of free room. Do it after the person copied off what they need, like any other try.
- **The maker's last version.** The newest official firmware for this exact model and region, often newer than what is on it.
- **Everything of route 5** in `references/choose/routes.md`: the clutter switched off, a newer browser, one good job. None of it needs the lock.

## Where the search ends

These aren't points on the list, whatever a thread says:

- paying a site for a code: many are frauds, and none is the maker;
- breaking a lock that the maker closed on purpose: a security hole, a leaked tool, opening the case to force a mode;
- anything about a carrier's lock, a screen lock or an account lock.

They can end the device for good, and the result can't be trusted with the person's accounts. If they ask, say so in a sentence and go on with the list. It is their device, and what they do on their own is their choice; you don't lead there.

## Keeping it open

Write down the date, what was checked, and the one missing thing. Makers do change their minds, and services come back under other names. When the person returns after some months, start with points 6 and 9: they change most.
