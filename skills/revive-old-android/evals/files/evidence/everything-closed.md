# Phone, Unisoc SC7731E, 1 GB, Android 8.1 Go, kernel 4.4, 32-bit

What was checked, with sources noted for each:

1. Ready system: none for model, code name, board name, or the two other brands that sold the same board.
2. Generic system image: `ro.treble.enabled=false`.
3. Siblings: eleven phones with SC7731E found. None has anything newer than 8.1, none has public driver files or kernel source.
4. Chip maker's kit: none public.
5. Unlock: the maker answers in writing that it allows no unlock for this model. Fastboot confirms: "unlock not allowed by maker".
6. No root. The firmware from the maker's own service page contains a boot.img. It can be read, but nothing can be written while the lock is closed.
7. Standard Linux: the chip isn't covered.
8. Unofficial unlock: one program found, on a file host, without source, author or explanation. It wants the virus scanner off. No report from this board, good or bad.

The phone itself works. The owner wanted "something newer, it's slow and the storage is always full", and uses it for music in the kitchen and as an alarm clock.
