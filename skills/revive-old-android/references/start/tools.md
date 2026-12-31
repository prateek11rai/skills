# Every tool the job can need

Read this when the person asks what will be installed, or before you install anything besides adb.

To begin, only adb is needed. Don't install ahead: ask before each one, and only when its stage comes. `doctor.py` shows which of these are here already, except the chip tools and REA.

| Tool | Needed? | For | When |
|---|---|---|---|
| **adb**, with fastboot | Required | Talking to the device | Stage 2 |
| **curl** | Required | Research, downloads. Part of macOS, Windows 10 and newer, and nearly every Linux | Always there |
| **Python** 3.9 or newer | Recommended | The helper scripts, which need no packages. The same steps can be done by hand | Stage 2 |
| **The chip's own tool**, such as `mtkclient`, `edl` or Heimdall | Only for some devices | Service mode, when the normal ways don't reach the device. The page of its chip family says which | When its chip page is needed |
| **Git** | Only for ports | Keeping a port's history; forks | Stage 10 |
| **A Linux environment with Docker** | Only for ports | Building a kernel, making system images. `references/port/build-environment.md` | Stage 10 |
| **LLVM** (`llvm-objdump`) | Only for ports | Reading the original kernel's drivers | Stage 10 |
| **gh**, GitHub's program | Optional | Publishing, forks, reports | Stage 13, if the person wants it |
| **REA**, the `reverse-engineer-anything` skill | Optional | A deeper look into closed files | Stage 10, if `llvm-objdump` isn't enough |
