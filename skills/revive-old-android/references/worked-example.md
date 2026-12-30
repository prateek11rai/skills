# A worked example: a 2014 tablet, Android 4.2 to 8.1

The port this skill was written from. Read it when you want to see what the routes and rules look like on a real device, or when the device in front of you is a MediaTek tablet of that time. The published result: [device repository](https://github.com/prateek11rai/android_device_iball_7271hd70) and [kernel](https://github.com/prateek11rai/android_kernel_iball_7271hd70).

## The device

An iBall Slide 3G 7271-HD70: a 7-inch tablet sold in India in 2014. MediaTek MT8312 (the tablet version of the MT6582), two cores, 1 GB of memory, 8 GB of storage, 1024 x 600 screen, 3G. It came with Android 4.2.2 and got one maker update, to 4.4. The maker's website no longer offers anything for it.

Its owner wanted a reading device. The reading app's add-ons need Android 8, which set the target.

## What the first read said

Over adb, nothing written:

- Android 4.2.2, a `user` build signed with **test keys**, not rooted.
- Chip and board names, which the maker's firmware and other devices' kernels were later matched against.
- 993 MB of memory, not the 512 MB the listings claimed.
- The names of the touch chip, sensors and radio chip, from the module list.

## What the research found

- No custom ROM, no recovery project, nothing for this model.
- One maker firmware (Android 4.4) on a file-sharing site, whose internal project name matched the board. A recovery someone once made, in a forum thread.
- Phones with the same chip family that reached Android 7 and 8.1. One of them had a developer's port of LineageOS 15.1 with public kernel source and driver files: the sibling.
- The chip's service mode answered without secure boot: effectively an open bootloader.

Route 3, a port.

## How the backup was made

The bootloader refused to write the recovery slot, and the chip-level tool lost data on the Mac's serial driver. The way in was the test keys: a small app signed with the public test key ran as the `system` user and could read and write the storage. It copied all 7.7 GB over USB, resumable, read three times for the firmware areas. No root, no buttons.

## The order things happened in

1. A tiny test system in the recovery slot, started with `adb reboot recovery`, with the original kernel.
2. The new kernel in that slot. Three failed starts, each read from the memory that survives a restart: a serial port without a clock, a display link set up too early, and a storage origin 8 MB off.
3. A black screen with everything "working". Found without eyes: the display block's brightness counter showed that a fully transparent layer was being drawn.
4. Touch: right at first sight, sideways when swiped. The driver turned positions that Android already turned.
5. Android 8.1, assembled from a finished LineageOS build for another phone, started from image files beside the original system. Six obstacles, one per failed start, among them the binder protocol, a path for another maker's Wi-Fi chip, and a kernel fault that hid the shared storage from every app.
6. The original Android replaced, after the owner's yes. The way back was then tried twice.
7. Part by part: sound, sensors, cameras, hardware video, GPS, FM radio, the 3G modem, sleep, security rules enforcing.
8. A lighter build for reading, from the owner's list.
9. Two public repositories, eight releases, a test bed.

## What nearly went wrong

| Fault | Hidden because | Found by |
|---|---|---|
| Battery charged to 4.35 V instead of 4.20 V, with twice the USB current, in four releases | It charged and showed a level | Searching the new kernel's tables in the original kernel's file |
| Restart a few seconds after every real sleep | A USB cable keeps the device awake, and every test ran over USB | The owner, using it unplugged |
| Files on the shared storage couldn't be overwritten | The storage test only created new files | An app's backup failing |
| Raw storage access 8 MB off | Nothing had written yet | Comparing the kernel log's partition table with the original |
| A photo of the owner in a camera test | The front camera was tested like the back one | The owner |
| Battery level 37 % on an empty battery | The driver doesn't count during sleep | The owner, after a day |
| A first installation cut short couldn't be restarted | It had never been cut short | Tests of the installer on a made-up device, written at the very end |

Every rule in this skill is one of these lines turned around.

## What it cost and what came out

About five days of sessions. One person, never asked to hold a button after the first minutes; a few looks at the screen, and a few finger swipes.

Works: screen, touch, rotation, Wi-Fi, Bluetooth, sound, both cameras, hardware video, GPS, FM radio, the 3G modem's signal, charging at the right voltage, sleep. Not tested: calls, SMS, mobile data, by the owner's choice. Open: it uses more power asleep than it should, and nobody found why; the advice is to switch it off overnight.

The owner reads on it every day.
