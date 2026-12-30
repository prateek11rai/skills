# Hardware: what to compare and how to check it

For a port, or for judging someone else's build. For each part: what to read from the original system before changing anything, how to check the new one, and what went wrong on the tablet this skill comes from. Add what you learn about the device to `2-research/hardware.md`.

- [The rule](#the-rule)
- [Battery and charging](#battery-and-charging)
- [Screen](#screen)
- [Touch](#touch)
- [Rotation and sensors](#rotation-and-sensors)
- [Keys](#keys)
- [Storage](#storage)
- [Sleep](#sleep)
- [Wi-Fi, Bluetooth, GPS, FM](#wi-fi-bluetooth-gps-fm)
- [Cameras](#cameras)
- [Sound and video](#sound-and-video)
- [Mobile network](#mobile-network)
- [Processor](#processor)

## The rule

A port inherits the numbers of the device it was made from, not only its drivers. Every voltage, current, pin, address, timing and table in the sibling's kernel is a guess about this device until it has been compared with the original kernel. "It works" is not that comparison.

Three ways to compare, from cheap to thorough:

1. **Read both.** The original kernel's values, taken from its file, next to the new kernel's source.
2. **Search the tables.** Take the constant tables of the new kernel and look for them, byte by byte, in the original kernel's file. A table that isn't found is the sibling's, not this device's. This is how the wrong battery was found.
3. **Run both drivers** in a processor interpreter and compare every pin change, register write and delay.

## Battery and charging

The part that can do physical harm.

| Read from the original | Why |
|---|---|
| The voltage it charges to (4.20 V, 4.35 V, 4.40 V) | **Fire.** A cell made for 4.20 V that is charged to 4.35 V ages fast, can swell, and can catch fire. Say the word fire to the person; until the value is right, charge only on the original system |
| Charging current from a USB port and from a wall charger | Too much heats the cell and can overload a computer's port |
| The capacity and voltage tables | The level shown is calculated from them |
| Temperature limits | Charging outside them is unsafe |

On that tablet the sibling was a phone with a 1500 mAh cell for 4.35 V. The tablet has about 2900 mAh for 4.20 V. Every version up to the fix charged it 0.15 V too high and took 1100 mA from USB ports instead of 500. Nothing showed it: it charged, and it showed a level.

Checks:

- The charge voltage, currents and tables equal the original's, by comparison, before the device is ever left charging on the new kernel.
- Charging current measured on the device matches the kind of charger. Try a computer's port **and** a wall charger, on, off and empty: `references/finish/off-empty-and-charging.md`.
- The level after a long sleep fits the battery's voltage. If the driver can't count while asleep, the level stays far too high: 37 % was shown on an empty battery. Measuring the rested battery after a sleep and correcting downwards fixed it.
- 100 % appears only when charging has ended.

A battery from 2014 has lost capacity. Tell the person that a short battery life may be the cell, not the software.

## Screen

Read from the original: panel size, timings, how it is connected, any chip between the processor and the panel, its power and reset pins, the backlight.

A black screen has a cause that can be found without eyes. Go from the panel backwards:

| Question | How |
|---|---|
| Is the backlight on? | Switch it between full and off and watch the battery's current reading: it moves clearly |
| Do the bridge chip and panel work? | Many display controllers can draw their own test pattern. This one needs a look, once |
| Is the picture black before it reaches the panel? | Some controllers count pixels by brightness; reading that tells whether anything but black is being sent |
| Is the picture there but transparent? | Check the layer's blending and alpha. A fully transparent first layer was the cause once |

Other things that went wrong: the panel's description claimed a control link that the new kernel then set up too early and stopped; and the refresh rate handed over at start was nonsense, which made all movement stutter. `dumpsys SurfaceFlinger` shows the rate Android believes; it should be about 60.

A crash of the system bar once froze the whole picture until a restart, because a closed display library never released the last picture's memory. Ending the system bar on purpose is now a test.

## Touch

Read from the original: the chip, its bus and address, interrupt, reset and power pins, and whether it needs firmware sent at every start. Some touch chips have no storage of their own; the driver sends thousands of values each time, and those values are particular to this panel. They are inside the original kernel.

- **Positions:** find out whether the original driver reports plain panel positions or already-turned ones. A newer Android turns touch together with the picture; if the driver turns as well, swipes go sideways while taps and pictures look right.
- **Proof needs a finger.** Injected taps skip the driver. Record the raw events of a real finger (`/dev/input/eventN`) and look at the numbers: corners, a swipe up, a swipe right. Recordings show what is typed, so never record while a password may be entered, and delete the file.
- An old panel can report a constant touch at one edge. Screen off and on cleared it; look for something pressing on the edge.

## Rotation and sensors

- The motion sensor's direction setting depends on what the system counts as the device's normal position. A tablet's original Android may count upright as normal while the new one counts wide; the direction value then differs from the original's.
- The same goes for the compass and for camera orientation.
- Turn the device through all four positions and read what Android reports. A simulated turn tests Android, not the driver.
- The lock screen has its own rotation rule, off for phones by default. On a tablet it then opens in the wrong direction when automatic turning is off.
- The start-up picture and the first moments are in the panel's built-in direction; nothing reads the sensor yet. That is normal.
- A maker may have built the same model with different sensors in different batches. The original kernel's list of drivers shows which ones it could handle.

## Keys

Read the key pins and codes from the original. Test with real presses, read as raw events. If a key gives nothing, test the pin itself by pulling it in software: on that tablet the software was right and the volume buttons were worn out, on the original Android too.

## Storage

- The partition table in the new kernel's log must equal the original's before anything writes.
- Chip makers count offsets from their own origin. A wrong origin shifts every raw access.
- Test writing in every way an app can: create, overwrite, extend, rename, delete, on the app area and on the shared storage separately. The shared storage is a file system of its own; overwriting a file failed there for five releases, because the test only ever created new ones.
- Apps must see the shared storage at all. One kernel fault hid it from every app.
- Test the memory card slot and USB host with real accessories, or list them as not checked.

## Sleep

- **Unplug the cable.** A connected cable holds the device awake.
- Start a sleep on purpose where the kernel allows it, with a timer to end it, so a test can cover it.
- Then the real thing: cable out, power key, wait a minute, wake. Look for a restart that nobody asked for in the system's own start log.
- What broke: the kernel cut the storage's power on the way into sleep and woke it with the wrong command. The device restarted seconds after the screen went off, and only without a cable.
- Measure what a night costs. Without a current sensor, compare the rested battery voltage before and after sleeps of the same length, switching one thing off at a time. If it stays high and no cause is found, say so and advise switching the device off overnight.

## Wi-Fi, Bluetooth, GPS, FM

- Wi-Fi: scan, join, load a page, survive a sleep. The device's hardware address should be the same after every start; if it changes, its calibration file wasn't carried over from the backup.
- Android's Wi-Fi library may switch the chip on in another maker's way. Two changed paths fixed it once.
- Bluetooth: its name, scanning, one real pairing.
- GPS: a library that waits forever for a missing helper service hangs Android's main process. Try it in a separate program first. A position needs open sky; without one, list it as not checked.
- FM needs headphones as an antenna.

## Cameras

- The original kernel may know several camera chips for one model. Find out which are in this device.
- Camera orientation depends on what the system counts as upright.
- Closed camera files expect one Android version's insides; a small adapter library usually fills the gaps.
- Test with the back camera on the table, by numbers: frame count, picture size, brightness. Delete what was taken.

## Sound and video

- Speaker and microphone: play a tone and record it at the same time; the recording must contain the tone.
- Headphone detection is a pin; test with real headphones or list it as not checked.
- Hardware video decoding and encoding often need the most patching. Compare the hardware decoder's pictures with a software decoder's, picture by picture. Check an encoded file with a tool that reports damage.
- Without the hardware decoder, video plays in software at a fraction of the speed, which on old chips means it stutters.

## Mobile network

- The modem is a computer of its own with its own software, and it is strict: its software version, the device's calibration files and the SIM-lock data all have to fit each other, or it stops itself.
- Those files exist only on the device and in its backup.
- Without the person's yes: no calls, no SMS, no mobile data. Signal strength, network search and airplane mode are enough to show the modem works.
- Radio logs contain the IMEI and SIM numbers. Hide long numbers when reading them, and keep them out of reports.
- Say honestly what wasn't tried. "Mobile data: built, never tested on a network" is a fine status line.

## Processor

Speeds and voltages come from the original kernel too. The sibling's lowest voltage was lower than this board's power chip supports. Compare the table, then watch for crashes under load and at idle.
