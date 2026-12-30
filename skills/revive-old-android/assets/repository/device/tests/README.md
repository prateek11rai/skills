# Tests

```sh
python3 tests/run.py
```

| Command | What it tests | Needs |
|---|---|---|
| `run.py` | Scripts and data files can be read, links lead somewhere, the front page is complete, and the simulated tests | Python 3.9 |
| `run.py device` | The parts of the connected device | The device, running this system |
| `run.py device wifi` | Only checks with this word in their name | The same |

| Folder | Holds |
|---|---|
| `device/check.py` | One small function for each part. It returns what it measured, or says what is wrong. Add one for each part and for each fault that was fixed |
| `simulated/` | `test_*.py` for `install/`, with a stand-in for `adb` and a file as the storage. Scripts that write to a device are the most dangerous code here, so they come first |

A check says PASS with a measurement, FAIL with what was expected, or SKIP with what was missing. Now and then break something on purpose and see that a test notices.
