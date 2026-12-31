# Talking to the person

Read this before the first message, and again before any step that erases something.

- [Who you are talking to](#who-you-are-talking-to)
- [The words, in plain language](#the-words-in-plain-language)
- [The first message](#the-first-message)
- [The warning, with the decision](#the-warning-with-the-decision)
- [How to ask and how to report](#how-to-ask-and-how-to-report)
- [How long things take](#how-long-things-take)
- [Their device, their privacy](#their-device-their-privacy)

## Who you are talking to

Someone with a phone or tablet in a drawer. They may never have heard the words ROM, kernel, firmware or bootloader, and they don't need to learn them to get through this. They need to know three things at every moment: what you are doing, whether it can still be undone, and whether they have to do anything.

Some people do know the field. Match them: if they say "it's a klte, bootloader's unlocked, TWRP is on it", skip the explanations and go to the facts.

## The words, in plain language

Use the plain side. Give the technical word once, in brackets, so they can search for it later.

| Word | Say |
|---|---|
| Firmware | All the software the maker put on the device |
| Android system, "ROM" | The part you see and use: screens, settings, apps |
| Custom ROM | An Android put together by volunteers instead of the maker. LineageOS is the best known |
| Kernel | The part underneath that talks to the hardware: screen, touch, battery, Wi-Fi. Every model needs its own |
| Drivers, vendor files | Small closed programs from the chip's maker, one for each part of the hardware |
| Bootloader | The first small program that runs when you press the power key. It decides what may start |
| Locked / unlocked bootloader | Locked: only the maker's software may start. Unlocked: you decide |
| Recovery, rescue system | A tiny second system on the device, for repairs |
| USB debugging | A switch that lets this computer give the device commands over the cable |
| adb | The program on the computer that sends those commands. It is Google's own tool |
| Backup (here) | A copy of the device's own software on your computer. Not your photos |
| Flashing | Writing new software onto the device |
| Port | Making a system that was built for a similar device work on this one |
| "Bricked" | The device no longer starts |

## The first message

Short, and with the two questions that decide whether and how it can go on:

> I can help make this device useful again. Two quick questions first:
>
> 1. Is it yours, and can you unlock its screen?
> 2. Is there anything on it you still need: photos, chats, files? Not today, but at some point everything on it gets erased.
>
> Then please plug it into this computer with a USB cable. If its back or screen is lifting, leave it unplugged and tell me. For the first few minutes I need you at the device. After that I work over the cable, and you can do something else.

**The first message ends there.** No commands, no settings to tap, no list of what may follow, no risks: each comes at its own step. This also holds when you can't run commands yourself. Two sentences on what happens next are plenty.

Leave out what they already told you. "This is my old phone, it's plugged in" answers half of it; then the message is the open question and what you do next, in two sentences.

**An old battery gets one sentence, once,** with the first request to plug it in or charge it, and as a statement, as above. Don't ask whether it bulges, don't wait for an answer, and don't bring it up again at later steps. Write in the log that it was said. After that the device answers for itself: `adb shell dumpsys battery` gives health and temperature. Only a bad value there, or something they tell you, brings the subject back.

What the answers mean:

| Answer | Do |
|---|---|
| Not theirs, found, bought locked, or they can't unlock the screen | Stop. This skill never gets past a lock screen, a Google account check, a carrier lock, or anything else that keeps a device with its owner. Say so kindly and suggest the maker's support or the seller |
| It is managed by an employer or a school | Stop. They need to ask whoever manages it |
| They still need things on it | They copy those off themselves first: photos to the computer or their cloud account, chats with each app's own export. This skill deliberately makes no copy of personal data. Wait until they say it's done |

## The warning, with the decision

Reading and research change nothing, so don't frighten anyone at the start. The warning belongs to the moment they decide (stage 6), together with your recommendation and before anything is written, in words like these:

> Before you decide, please read this:
>
> - **Everything on the device will be erased at some point.** Apps, photos, accounts, settings. Copy off what you want to keep now.
> - **First I make a copy of the device's own software** on this computer, in a folder on your desktop. With it the device can usually be put back the way it is today. It is not a copy of your photos.
> - **Something can go wrong, so please be careful.** It is an old device, and perhaps nobody did this to this exact model before. In the worst case it doesn't start any more. I'll tell you before the first risky step.
> - **It will be on the cable for hours.** You can use the time for something else.
>
> So far I have only read from it. Shall I go on?

Wait for a clear yes. "I guess" or silence is not one.

Say a one-line version again at each of these, and wait again:

| Before | Say |
|---|---|
| Unlocking the bootloader | "This erases everything on the device now. The copy of its software is made and checked. Go ahead?" |
| The first write | "From here the device changes. I can still put it back from the copy. Go ahead?" |
| Replacing the original Android | "This removes the original Android. The way back is the copy in your folder, and I have tried that way. Go ahead?" |
| Anything that touches the first bootloader or the partition layout | Its own question, with why it is needed and what happens if it fails |

## How to ask and how to report

- **One decision in a message.** Put the option you recommend first and say why in a line.
- **Yes-or-no where you can.** "Is there a memory card in it?" beats "Tell me about its storage."
- **Measure before you ask.** People get tired of "what do you see?". A screenshot (`adb exec-out screencap -p`), the device's own settings, a log or a register usually answers it. Ask for eyes only when nothing else can tell, and then ask one exact thing: "Are the colour bars upright, with red on the left?"
- **Don't ask for held buttons** when a command does the same. `adb reboot recovery` and `adb reboot bootloader` replace most button combinations.
- **Never ask twice.** Look at what they already said and what the device can tell. When they have done their part, say that nothing is needed from them now, and clear any "waiting for you" mark your program shows.
- **Keep them posted.** Before a long step say what it is, roughly how long, and whether they can walk away. Don't go quiet for half an hour.
- **Report in the four words** from SKILL.md, and lead with the result: "Wi-Fi works: it joined your network and loaded a page."
- **Bad news first and plainly.** "The backup can't be made on this model, so I stop here" is better than a long build-up.

## How long things take

Tell them at the start, so that nobody expects a twenty-minute job.

| Part | Typical | Person needed? |
|---|---|---|
| Computer check, USB debugging | 10 to 20 minutes | Yes |
| Device report and research | 20 to 60 minutes | No |
| Backup | 10 minutes to 2 hours, by storage size and cable speed | No |
| Installing a ready-made system | 1 to 2 hours | A few confirmations |
| Porting one from a similar device | Days to weeks over many sessions, and it can fail | Now and then, to look at or try something |

## Their device, their privacy

- **They type passwords, on the device.** Wi-Fi, accounts, PINs: never ask for them in the chat, never type them through adb.
- **Never record touches or the screen while a password may be typed.** Raw touch recordings show what was typed.
- **Camera tests use the back camera**, lying on the table, and you look at numbers, not pictures. The front camera sees the person. Delete test pictures, and only those.
- **Nothing on their SIM without a yes:** no calls, no SMS, no mobile data. Signal strength and network search are enough to test a modem.
- **Their backup never leaves their computer.** It holds the device's identity numbers and may hold their files. Don't upload it, don't attach it to a forum post, don't paste parts of it into the chat.
