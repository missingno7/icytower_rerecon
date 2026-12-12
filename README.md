# Icy Tower 1.5.1 · SDL3 port v1.1

This is the `portable-sdl3` branch. It runs the reconstructed game with SDL3, a fixed
50 Hz simulation, optional interpolation, widescreen rendering and gamepad or touch input.

**You need your own Icy Tower 1.5 installation.** No original executable or game data is
included. Place the port alongside the installation's `data/` and `characters/` folders,
or use `--data`. Profiles and saves go to a per-user folder.

- [Installation and controls](packaging/README.txt)
- [Build, settings and command-line options](PORT.md)
- [Android setup](docs/port/ANDROID.md)
- [What's changed in v1.1](packaging/NOTES.md)
- [Tests and replay checks](docs/port/TESTING.md)

## Build from source

With CMake, Ninja, a C compiler and Python 3.10+ installed, run from the repository root

```sh
python tools/port/build.py
build/port/release/icytower --data "path/to/Icy Tower 1.5"
```

On Windows the build produces `icytower.exe`. The distributable ZIP names it
`icytower-port.exe` so it can coexist with the original.

## Reconstruction and port

The [historical reconstruction at d9f72e3](https://github.com/missingno7/icytower_rerecon/tree/d9f72e3)
matches all 253 game functions and all 25 game code sections. That result covers the
historical build. The SDL3 port uses adapted source and its own [regression tests](docs/port/TESTING.md).
See [provenance and scope](docs/port/BASELINE.md) for what each check establishes.

For work on this branch use CMake and `tools/port/`. The historical matching files in this
checkout describe the original fork point. Run matching tools only on the matching branch.
