# Icy Tower SDL3 port v1.1

This update restores a missing idle animation and keeps both renderers in sync. It uses
the completed function and code-section reconstruction of Icy Tower 1.5.1 as its reference.

- The second idle pose now appears on timer counts 25 through 36. The faithful and modern
  renderers use the same frame, position and facing direction.
- The replay browser sorts tied results by path. Saved replay names are limited to the
  supported length. Empty playback no longer divides by zero when drawing the progress bar.
- The game loop and collision code are easier to maintain. Redundant conditions used to
  reproduce historical compiler output have been removed from the port.

The replay format, 50 Hz simulation and save locations are unchanged. In the Windows
comparison, all 310 completed replay results matched the rebuilt reference. Three known
endless synthetic recordings timed out in both builds.

## Installation

Use your own Icy Tower 1.5 game files. The packages contain no original game data.

- **Windows x64** · Extract `IcyTower-port-v1.1-windows-x64.zip` and place
  `icytower-port.exe` next to the game's `data` and `characters` folders.
- **Linux x86-64** · Extract `IcyTower-port-v1.1-linux-x86_64.tar.gz` and run
  `./icytower-port --data "/path/to/Icy Tower"`.
- **macOS** · Extract `IcyTower-port-v1.1-macos-universal.zip`. Place `IcyTower.app`
  next to the game folders. The app is ad-hoc signed.
- **Android** · Install `IcyTower-port-v1.1-android.apk`. On first launch the app shows
  where to copy `data` and `characters`. This sideload build uses the project's debug signing setup.

See [the installation guide](README.txt) for controls, settings and platform details.
