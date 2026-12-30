# Tools for the {{DEVICE}}

| File | What it does |
|---|---|
| `check.py` | Compares the values in this source with those of the original kernel. Needs only Python |
| `values.json` | Those values: battery, currents, pins, screen, touch |

A row of `values.json`:

```json
{"what": "highest charging voltage, in microvolts", "file": "path/in/this/tree.h", "find": "V_CHARGE_MAX\\s+(\\d+)", "original": "4200000", "read_from": "the original boot.img, function name"}
```

`find` is a pattern with one group, which must equal `original`. A difference that is there on purpose gets `"ours"` with our value and `"because"` with the reason. Start with everything that touches the battery.

## Trying a kernel on the device

TODO: the command that starts it once from the recovery slot, how to read its log, and how to go back.
