# Weighing an unofficial way to open the lock

Read this when `references/protect/when-the-lock-is-closed.md` is worked through, or when the person brings a tool or a guide. "Unofficial" is not a verdict. Some of these ways are public, understood and used by many; some are a fraud or the end of the device. Find out which one this is, say it plainly, and let the owner decide.

- [What this is about, and what not](#what-this-is-about-and-what-not)
- [First: is it worth it](#first-is-it-worth-it)
- [Nine questions](#nine-questions)
- [Kinds, from gentle to rough](#kinds-from-gentle-to-rough)
- [The verdict](#the-verdict)
- [Telling the person](#telling-the-person)
- [Doing it](#doing-it)

## What this is about, and what not

It is about one lock: the maker's lock on the bootloader, on a device that belongs to the person. The maker stopped caring for it, and the owner wants to go on using it.

It is not about locks that keep a device with somebody else: screen, Google account, carrier, a lender or shop until it is paid off, an employer or a school. No assessment makes those a yes.

You weigh what others have published and explained. You don't look for new holes, and you don't put a method together from pieces of several threads.

## First: is it worth it

Before any risk: **what would run on it afterwards?** Name the system or the port, with its state (`references/choose/routes.md`). An open lock with nothing to install is a risk for nothing. If route 5 gives the person what they want, that is the better way. In any case, offer in your first answer what you can improve on the present system without an unlock: the person has something to say yes to while you look.

## Nine questions

Answer each with a source, in the table "An unofficial way" of `2-research/decision.md`. "Probably" is a "not known".

| # | Question | Good | Bad |
|---|---|---|---|
| 1 | Whose device and whose lock? | The person's own, paid, no manager, screen and accounts are theirs | Anything else: end |
| 2 | What does it do, step by step? | Its author explains it, and you can say it in three sentences | "Just run it" |
| 3 | Can the program be read? | Public source, from the project's own page, a version and a checksum | Only a finished program on a file host; it wants the virus scanner off, money, an account or the IMEI |
| 4 | Is it for **this** one? | Exact model, board, chip and software version are named | "Should work on all of them" |
| 5 | Who did it? | Several people, independently, with this board, and what went wrong for others is known | One post, or only the seller says so |
| 6 | What does it write, and where? | Nothing lasting, or one small area that is named | The first bootloader, the identity areas, or nobody knows |
| 7 | What if it stops halfway? | A restart brings the old system back, or the official firmware and a tried way to write it are at hand | Nobody came back from it |
| 8 | Does it need other steps with their own risk? | None | An older firmware first (some devices refuse it for good), or opening the case |
| 9 | What remains afterwards? | An unlocked device like any other | A hole left open, a changed program, a lost function |

Read the source before it runs, at least for three things: what it sends to the device, what it writes, and whether it talks to the internet. A subagent can collect the reports for 4 to 7; tell it to look for failures first.

The law on opening one's own device differs from country to country, and a warranty ends. Say so once; don't play the lawyer.

## Kinds, from gentle to rough

Always take the gentlest one that fits. Never go rougher because it is quicker.

| Kind | What it means | Typical danger |
|---|---|---|
| The door was never shut | The chip's service mode answers by itself, or the bootloader starts anything | Only what any write has |
| Software only, nothing lasting before the unlock | A restart undoes a failed try | Data erased |
| Software only, writes a small named area | The code or mark that says "unlocked" | That area: copy it first, if it can be read |
| Needs an older official firmware first | The hole was closed by an update | Devices that count versions refuse to start for good. Find out before, not after |
| The case has to be opened, a contact bridged | Forces the service mode | Broken glass, torn cables, a pierced battery, a short in the wrong place. A repair shop can do this part |
| Writes the first bootloader | The very first program | Final on many chips. Promise 5 forbids it, and that holds here too |

## The verdict

| Verdict | When | Do |
|---|---|---|
| **Sound** | All nine good | Recommend it, with its price: data, warranty, time |
| **Possible, with a named risk** | 1 to 6 good, and in 7 to 9 something bad that you can name | Explain that risk and the gentler alternatives. The person decides. Don't push |
| **Not with what we know** | A "not known" among them, or 5 is bad | Not a no. Name the missing fact and how to find it, and look for it |
| **Not this one** | 1, 2, 3, 4 or 6 is bad | Say which point failed. Look for another way, not for an excuse |

A site that sells codes fails at 3: nobody can check what it does or whether it is the maker's code. Leaked maker's tools and signed files fail there too: they come from no page of their owner, and carry what a stranger put in.

A no from the maker in writing doesn't end this. It says that there is no official way.

## Telling the person

> There is no official way, but there is another one. In short: [three sentences]. It was made for exactly this board, its source is public, and [number] people report that it worked; [number] had trouble, mostly [what].
>
> What can happen: [the one named risk]. In the worst case the device is gone. What we would gain: [the system]. Without it I can still [the gentler offer].
>
> If losing it would hurt, leave it. Would you like to try?

Ask it as an open question, and wait. "You're the expert" is not a yes: ask whether they could live without the device. A device they depend on every day gets a "rather not" from you.

## Doing it

1. Everything that can be copied is copied, checked and sealed first. If a closed lock prevents a full copy, say what is missing; the maker's firmware for exactly this version must then be at hand.
2. Follow the project's own guide, in the version you read, exactly and in order. Anything on the screen that isn't in the guide: stop and read.
3. First command a read. Its answer must match the device report.
4. One try. If it fails, find out why before a second one.
5. If the case has to be opened: the person or a repair shop, never in a hurry, with a repair guide for this exact model and a photo of this exact board. Not with a lifted or damaged battery. No photo, no bridging.
6. Log it. Afterwards read the lock state, and go on at stage 9 as after any unlock.
7. Tell others with the same board how it went, if the person agrees. That is how question 5 gets better answers.
