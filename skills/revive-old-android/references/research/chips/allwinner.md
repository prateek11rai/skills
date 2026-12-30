# Allwinner

Tablets and boxes with A10, A13, A20, A23, A31, A33, A64.

## How far others got

No official LineageOS. Two other ways lead further than most people expect:

- **Today's Linux runs on many of them.** The linux-sunxi community brought A10 to A64 into the standard kernel, and the open graphics driver Lima covers their Mali-400 and Mali-450. For a reader, a kiosk or a small server that is a real second life.
- **Android on that same open base.** GloDroid builds Android on the standard kernel and open graphics for some Allwinner boards. Its own list is short, but people carry it to new devices.

## Closest to the chip

1. linux-sunxi's wiki and the standard kernel: board descriptions for hundreds of tablets. The closest there is, and in the open.
2. Allwinner's own kit, as published by makers of small computers with the same chip. Its Android version is the newest with working closed graphics.
3. The tablet's own `script.bin` or `sys_config.fex`: a plain list of every pin, the screen's timings and the touch chip. It answers most of what reading the kernel would.

## Service mode

| | |
|---|---|
| Service mode | FEL, `1f3a:efe8` |
| Tools | The open `sunxi-tools` (`sunxi-fel`), github.com/linux-sunxi/sunxi-tools; the maker's PhoenixSuit and LiveSuit |
| Useful property | Most of these start from a memory card before the built-in storage. A trial system on a card leaves the device untouched: the safest kind of experiment there is |
| Knowledge | The linux-sunxi community documented hundreds of these tablets, including which boards hide behind which brand |
