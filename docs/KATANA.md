# GE-Proton Katana

This local profile targets the MSI Katana 15 B12VGK with a Core i7-12650H,
16 GiB of RAM and a GeForce RTX 4070 Laptop GPU. It has its own Steam tool
name so other Proton versions can stay installed.

## Use in Steam

Fully exit and reopen Steam. For one game, open **Properties → Compatibility**,
enable the compatibility tool override and choose the installed **Katana**
build. By default, the tool name is the release in `VERSION` followed by
`-Katana`, for example `GE-Proton11-18-Katana`.
Keep the game's launch options when comparing runs. Use the same scene twice
to allow shader caches to warm up, then compare frame times.

* To skip the runtime defaults for one game, use `PROTON_KATANA=0 %command%`.
  The compiled CPU target stays the same.
* To restore the original binaries, select the previous compatibility tool.
  Steam shares the game's prefix between versions. Back up any local saves
  before trying an older Proton version with an existing prefix.

## Runtime behavior

The i7 has six performance cores with SMT and four efficiency cores. When
all 16 logical CPUs are available, DXVK gets 10 shader compiler workers to
reduce contention during gameplay. This can lengthen initial compilation.
The profile leaves CPU affinity and Wine topology alone. Explicit topology
limits, DXVK settings and local `dxvk.conf` files take priority.

If Steam supplies a shader directory without an NVIDIA cache path, the
profile uses `nvidiav1` there and defaults to a 4 GiB disk limit. A missing
or inaccessible directory leaves the driver's defaults in place. The
profile preserves the existing DXVK and VKD3D-Proton caches.

The target system runs Mint 22.3 on Cinnamon/X11 at 1920×1080 and 144 Hz.
Vulkan already selects the NVIDIA GPU. Games keep control of frame rate,
VSync and Reflex, and GE keeps its per-game NVAPI rules. The profile leaves
GPU memory allocation to the driver and translation layers.

Linux 7.0.0-44-generic provides NTSync as a module. Wine can use it when
`/dev/ntsync` is available and falls back to FSync on this system. See
[NTSync](../README.md#enabling-ntsync) for optional host setup. The build
doesn't change the BIOS, kernel, power profile or system limits.

## Rebuild from source

Use a fresh checkout with the pinned submodules and the usual Steam Runtime
SDK container engine. Follow the [patch preparation steps](../README.md#building)
in a disposable checkout. The upstream preparation script resets submodules
and removes untracked files. From the prepared repository root, run

```sh
mkdir build-katana
cd build-katana
../configure.sh --katana
make redist
```

Use a separate build directory for each CPU target. The full build defaults
to four Make jobs and two jobs per Ninja invocation. Both architectures use
Alder Lake scheduling. The i386 instruction baseline stays at Nocona, and
x86-64 uses x86-64-v2 plus BMI, BMI2, LZCNT and MOVBE. DXVK's Windows build
rejects AVX because of stack alignment constraints. Avoid `-march=native`
and keep this build on a compatible CPU.

Run `python3 -B -m unittest discover -s tests` from the repository root to
check profile behavior without launching a game.
