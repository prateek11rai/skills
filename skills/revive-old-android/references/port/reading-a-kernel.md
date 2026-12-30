# Reading a maker's kernel

Read this when nobody published the source for this device, or when a port needs this device's own numbers. The kernel file that runs on the device knows every chip, pin, address, voltage and wait. This is how to get them out, and how to prove that the new driver does the same.

- [What this is for](#what-this-is-for)
- [Step 1: get the kernel file](#step-1-get-the-kernel-file)
- [Step 2: take what is free](#step-2-take-what-is-free)
- [Step 3: give the functions their names back](#step-3-give-the-functions-their-names-back)
- [Step 4: find the driver](#step-4-find-the-driver)
- [Step 5: read what it does](#step-5-read-what-it-does)
- [Step 6: write or adapt the new driver](#step-6-write-or-adapt-the-new-driver)
- [Step 7: prove it without the device](#step-7-prove-it-without-the-device)
- [What to read first](#what-to-read-first)

## What this is for

Making hardware the person owns work with other software. Read facts out of the file: which pin, which value, how long. Write new code from the facts; don't copy the maker's code. The kernel is under the GPL, so also ask the maker for its source (`references/research/what-exists.md`); an answer saves weeks.

You need a relative's kernel source that builds, and this device's kernel file. You don't need the device for most of it.

## Step 1: get the kernel file

From the backup (`boot.img`, and `recovery.img`, which often holds a second version), or from the maker's firmware. If the maker released two Android versions, read both: what they agree on is the hardware, and where they differ is worth knowing.

```sh
python3 scripts/kernel_facts.py boot.img --find CHIPNAME --out FOLDER
```

It unpacks the kernel and says its version, who built it, whether settings and function names are inside, and which hardware descriptions it carries.

## Step 2: take what is free

Much is written in plain sight. Take it before opening a disassembler.

| Source | Gives | Where it exists |
|---|---|---|
| **Hardware description** (device tree), from `kernel_facts.py --out` | Chips, bus addresses, pins, voltages, panel timings, nearly everything | Qualcomm from about kernel 3.10, many others from 3.18. Turn it into text: `dtc -I dtb -O dts hardware-1.dtb` |
| **Kernel settings**, inside the kernel or `/proc/config.gz` | Which drivers were built, for which chips | When the maker left them in |
| **`script.bin`** on Allwinner, `parameter` on old Rockchip | Pins and screen timings as a list; the storage layout | Those chips |
| **The running device**, read only: `/proc/interrupts`, `/proc/iomem`, `/sys/bus/i2c/devices`, `/sys/bus/platform/drivers`, `/proc/bus/input/devices`, `/proc/partitions` | Which chips are really fitted, on which bus and address | Everywhere, some of it only with root |
| **`/sys/kernel/debug`**: `gpio`, `pinctrl`, `regulator`, `clk` | The state of pins, voltages and clocks right now | With root, if the maker left it on |
| **The start-up log**, `dmesg` right after a start | Order of start-up, chip numbers that were read back, panel name | Root, or an old Android |

A maker's kernel often knows several screens and cameras for one model. The running device says which one is in yours.

## Step 3: give the functions their names back

Most kernels carry a packed list of their own function names (kallsyms). With it, the file becomes readable:

- `vmlinux-to-elf` (github.com/marin-m/vmlinux-to-elf, GPL 3.0) turns nearly any kernel, 32 or 64 bit, into a file that `objdump`, `gdb` and Ghidra open with names.
- For 32-bit ARM kernels of version 3.x, two short scripts from the port this skill comes from do the same without anything to install: `study/kallsyms.py` and `study/make_elf.py` in github.com/prateek11rai/android_kernel_iball_7271hd70, folder `tools/iball-7271hd70`. They are not part of this skill. Fetch them when you get here, after telling the person, into `3-work/`:

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/prateek11rai/android_kernel_iball_7271hd70 DEVICE_FOLDER/3-work/kernel-tools
```

```sh
git -C DEVICE_FOLDER/3-work/kernel-tools sparse-checkout set tools/iball-7271hd70/study
```

Then:

```sh
llvm-objdump -d --no-show-raw-insn stock.elf
```

If the names were left out, start from texts instead: find the driver's message, then the code that uses its address. If the `reverse-engineer-anything` skill is installed, it helps with this part.

## Step 4: find the driver

1. Start from a name that the device itself reported: the touch chip from `/proc/bus/input/devices`, the panel from the log.
2. Look for functions with that name, and for the usual ones: `…_probe`, `…_init`, `…_resume`, `…_suspend`, `lcm_init`, `…_power_on`, `kdCISModulePowerOn` for MediaTek's cameras.
3. Look for the table with the driver's name in it. It points to its functions.
4. Look for constant tables: panel start-up lists, camera register lists, touch firmware, battery curves. They are long runs of small numbers and can be taken out whole.

## Step 5: read what it does

Write a plain list for each driver, in order. Nothing else is needed from the code:

```
power on:  GPIO 112 -> 1,  wait 20 ms
reset:     GPIO 10  -> 0,  wait 10 ms,  -> 1,  wait 50 ms
i2c 0x40:  write 0xE0 = 0x88,  wait 10 ms,  write 0x80 = 0x03 ...
interrupt: GPIO 9, falling edge
```

- Calls that set a pin have the pin and its value as plain numbers just before them. On MediaTek that is `mt_set_gpio_mode`, `_dir`, `_out`; on Qualcomm `gpio_request` and `gpio_direction_output`; on newer kernels the numbers are in the hardware description.
- One script that lists every such call with its function shows at a glance which driver owns which pin, and later whether the new kernel still uses a pin of the sibling. `study/pins.py` in the repository above does it for MediaTek.
- Note the waits. A driver without its waits works on some mornings.
- Mark each fact with where it was read. A guess gets the word guess.

## Step 6: write or adapt the new driver

Look for an existing one first: in the relative's kernel under other names, then in other published kernels for the same part. Two of three cameras' drivers were found that way. Keep author, licence and origin in the commit.

Then replace the numbers: every pin, address, voltage, direction, size and table of the other device. A pin that means "touch reset" there may be "screen power" here. On the example tablet the sibling's speaker pin powered the screen.

If there is none, write one from the list of step 5. Most touch, sensor and panel drivers are a few hundred lines around that list.

## Step 7: prove it without the device

Before the first start, compare the two kernels with each other:

1. **Tables:** search for each constant table of the new kernel, byte by byte, in the original. One that isn't found is still the sibling's. This found a battery that would have been charged 0.15 V too high.
2. **Steps:** run the original function and the new one in a processor emulator (Unicorn, or a small interpreter of your own) with every call to the outside answered by a stand-in that writes down pins, registers and waits. Compare the two lists line by line. In the example, 18 such comparisons became an automatic check that runs before every change.
3. **Limits:** charging voltage and current, temperature limits, processor voltages. Compare by hand as well. They can do harm without any visible sign.

Equal lists are strong evidence, not a test. The device has the last word.

## What to read first

| Read | Because |
|---|---|
| Battery and charging | The only part that can hurt somebody |
| Storage origin and layout | A wrong origin writes into the wrong area |
| Where the old kernel keeps its log over a restart | Makes every later failure readable (`references/port/failed-starts.md`) |
| Screen: power pins, panel list, bridge chip | First thing the person sees |
| Touch: pins, address, firmware | Second thing |
| The rest | In the order of `references/port/porting.md` |
