# The build environment

Only a port (route 3), or rebuilding someone's port, needs this. Everything before it, and every ready system, works without it. Read it before the first kernel build.

- [What needs what](#what-needs-what)
- [Why Linux](#why-linux)
- [Setting it up](#setting-it-up)
- [Working in it](#working-in-it)
- [Reading closed files](#reading-closed-files)

## What needs what

Ask before each install, and only when its stage comes. `doctor.py` shows which of these are here already.

| Tool | Needed for | When |
|---|---|---|
| **adb**, fastboot | Everything | Stage 2 |
| **Python** 3.9 or newer | The helper scripts. Without it the same steps can be done by hand | Stage 2 |
| **curl** | Research, downloads. Part of macOS, Windows 10 and newer, and nearly every Linux | Always there |
| **Git** | Keeping a port's history; forks | Stage 10, ports |
| **A Linux environment with Docker** | Building a kernel, making system images | Stage 10, ports |
| **LLVM** (`llvm-objdump`) | Reading the original kernel's drivers | Stage 10, ports |
| **gh**, GitHub's program | Publishing, forks, reports | Stage 13, if the person wants it |
| **REA**, the `reverse-engineer-anything` skill | Optional: a deeper look into closed files | Stage 10, if `llvm-objdump` isn't enough |

Room: about 20 GB for a kernel and an assembled system; 200 GB or more, and 16 GB of memory, only if Android itself is compiled, which `references/port/porting.md` avoids.

## Why Linux

- Old kernels build only with old compilers, which exist for Linux.
- Kernel source has files whose names differ only in capital letters. macOS and Windows merge them, and the kernel is then silently broken. **Unpack and build inside Linux's own disk**, not in a folder shared from the Mac or from Windows.
- System images are Linux file systems, with owners, permissions and security labels that other systems don't keep.

## Setting it up

| Computer | Use | Install |
|---|---|---|
| Linux | Docker or Podman, directly | The distribution's own package |
| macOS | Colima, a small free Linux machine, with Docker's command line tool | `brew install colima docker` |
| Windows 10 or 11 | WSL 2, Windows' own Linux | `wsl --install -d Ubuntu`, then Docker inside it |

macOS, once Colima is installed:

```sh
colima start --profile revive --cpu 4 --memory 6 --disk 60
```

Windows needs administrator rights and a restart for WSL; tell the person before, and let them do it. Docker Desktop also works on macOS and Windows; companies above a certain size need a paid licence for it, so prefer the free ways above.

Tested: Colima on a Mac with Apple silicon, which built the example's kernel. Linux and WSL follow their own documentation and were not run for this skill.

## Working in it

- **adb stays on the computer itself.** The Linux machine only builds. A USB device passed into a virtual machine drops out at the worst moment.
- Give the work its own profile or container, so nothing of the person's is touched, and say that it can be deleted at the end.
- Write the compiler into a `Dockerfile` with a fixed base image. For 32-bit ARM kernels up to 3.18, GCC 4.8 or 4.9 is the usual one: Ubuntu 16.04 still offers it. The kernel's own README or its first commits name what it was built with.
- Bring the kernel's changes in as a Git commit or a diff, and take only the finished image out.
- On an ARM computer, ready-made compilers from Google are for Intel processors. Use the distribution's cross compiler instead.

## Reading closed files

`llvm-objdump` with the kernel's own symbol table was enough for every driver in the example. For closed libraries that must be understood in depth, the REA skill can help. The person may have it already; otherwise offer it, and install it only with a yes:

```sh
npx skills add morluto/rea --skill reverse-engineer-anything
```

It needs its own program besides the skill; its text explains that. Use it to learn what a file does so that a replacement can be written, and for nothing else.
