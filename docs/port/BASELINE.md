# Reference builds for the SDL3 port

| Revision | Scope |
|---|---|
| `70ece2a` | Original fork point and v1.0 reference. 251 strict functions, two bounded equivalence results. |
| [`d9f72e3`](https://github.com/missingno7/icytower_rerecon/blob/d9f72e3/FREEZE.md) | v1.1 reference. 253 strict game functions, all 25 game text contributions including layout and resolved fixups, and an ordinary source link. |
| SDL3 port (`v1.1`) | Adapted C, SDL3 and portable arithmetic. Validate with the [port tests](TESTING.md). |

The historical proof leaves full objects, compilation units, vendor code, the complete
executable and runtime identity open. No original executable is run. The replay reference
is a separate executable compiled from the reconstructed source.

## Reproduce the reference

Follow the [historical setup](../../README.md#setup-and-reproduce) to bootstrap the
pinned toolchain and verifier inputs. The historical sources here match `d9f72e3`.
Run `python tools/verify.py --all`, then `python tools/link.py`. Confirm that the link
closes and check the hash of `build/link/diagnostic-game.exe` against the
adjacent `link.json`. Copy that output into the port's ignored `build/oracle-ref/` as
`icytower-d9f72e3.exe`, alongside its runtime DLLs, the local data and recorded replays.
Keep the original installation executable out of this directory.

The Windows v1.1 comparison used the diagnostic build with SHA-256
`0e6fc4605556fafff6229b7df5606d8603d40ae1b4eaf6b4f6adf2c62860471b`.
This identifies the tested file. Local paths and link timestamps can affect other builds.
The earlier `icytower-ref.exe` supplied the original synthetic CI output hashes.
Retain those independent expectations when changing the port.

## What transferred

- `draw_frame` now selects the recovered idle frames using a separate timer read at each
  reached decision. The software drawing path passes that pose directly to the snapshot.
- `play` retains the SDL scheduler. The draw decision gates both drawing and presentation.
  The headless checker returns inside the XML output path.
- `for_each_directory` reserves space for the wildcard and terminator. The historical
  append spelling only influenced compiler layout.
- The port shares the floor correction across collision modes. The legacy midpoint sweep
  remains eligible after an ignored initial contact. The x87 correction is preserved.

The historical sources retain their compiler steering and proof records. Keep SDL3
adaptations under `port/` and port regression tests under `tests/port/`.
