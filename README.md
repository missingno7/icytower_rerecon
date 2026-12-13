# Icy Tower 1.5.1

This repository contains the [SDL3 port](#sdl3-port-v11) and the
[historical reconstruction](#historical-reconstruction). The matching verifier
checks the 25 original units in `src/` and their headers in `include/`.
CMake builds the port with adaptations in `port/src/` and `port/include/`.

## SDL3 port v1.1

The port runs the reconstructed game with SDL3, a fixed 50 Hz simulation,
optional interpolation, widescreen rendering and gamepad or touch input.

**You need your own Icy Tower 1.5 installation.** No original executable or game data is
included. Place the port alongside the installation's `data/` and `characters/` folders,
or use `--data`. Profiles and saves go to a per-user folder.

- [Installation and controls](packaging/README.txt)
- [Build, settings and command-line options](PORT.md)
- [Android setup](docs/port/ANDROID.md)
- [What's changed in v1.1](packaging/NOTES.md)
- [Tests and replay checks](docs/port/TESTING.md)

### Build the port

With CMake, Ninja, a C compiler and Python 3.10+ installed, run from the repository root

```sh
python tools/port/build.py
build/port/release/icytower --data "path/to/Icy Tower 1.5"
```

On Windows the build produces `icytower.exe`. The distributable ZIP names it
`icytower-port.exe` so it can coexist with the original.

See [provenance and scope](docs/port/BASELINE.md) for how the port is tested
against the reconstructed source build.

## Historical reconstruction

All **253 game functions** have strict `FUNCTION_MATCH` status. All 25 historical
game units match their complete `.text` contributions after relocation resolution.
The ordinary source link closes. [FREEZE.md](FREEZE.md) describes the evidence
and its limits. [recovery.json](recovery.json) records the current accepted state.

The migration baseline was 211 FUNCTION_MATCH, 41 DIFFER and 1 CODEGEN_SIMILAR.
Object, compilation unit, whole-executable and runtime identity remain unproven.

The workflow is **evidence → scratch search → strict acceptance**.

## Setup and reproduce

Use Windows and Python 3.10+ with its standard library, from this directory:

```powershell
python tools/bootstrap.py
python tools/verify.py --all
python tools/test.py
python tools/audit.py
```

Setup copies the hash-locked tools and user-supplied oracle into ignored
`build/local/`. It reads local inputs from `toolchain/tdm-gcc-4.4.1-tdm-2/`
and `assets/` by default. To specify other locations, supply `--toolchain-dir PATH
--analysis-dir PATH --fixture PATH`. See
[toolchain/README.md](toolchain/README.md) for identities and required files.
No executable, runtime DLL, game asset, generated object or library is tracked.

```powershell
python tools/build.py game-timer       # compilation never reads the oracle
python tools/link.py                  # ordinary diagnostic source link
python tools/evidence.py --rebuild    # regenerate indexed oracle facts
```

The diagnostic game is never automatically executed. Xiph and original
import-library identities have remaining limitations described in
[third_party/README.md](third_party/README.md).

## Work on a function

See [Diagnosing the last few mismatches](MATCHING.md) for a reproducible
negative control, branch and lifetime checks, and examples where identical
function bytes produced different results elsewhere in the unit.

```powershell
python tools/context.py create_profile
python tools/context.py create_profile --locals
python tools/context.py create_profile --asm
python tools/context.py create_profile --callers
python tools/context.py create_profile --history
python tools/search.py create_profile candidates\a.c candidates\b.c
python tools/promote.py create_profile candidates\winner.c
```

Candidate `.c` files contain **one braced function body**, without a declaration
or signature. Use ASCII or the original CP1252 encoding. The complete historical
TU is materialized temporarily; surrounding source is preserved byte-for-byte.
Use `--target game-profile` or `game-profile::create_profile` for ambiguous names.
Never edit canonical source merely to experiment. Scratch copies are independent
files and are removed after compilation, including on failure.

A search call is a reasoning round with as many variants as useful. Optional
`--meta round.json` records `round`, `parent`, `family`, `description`, `prediction`
and `falsifier`. `--insight "..."` records new knowledge when output repeats.

```json
{"family":"local-declaration-order","prediction":"One fewer stack spill",
 "falsifier":"Frame and instruction order remain unchanged"}
```

Responses include strict status, sizes, differing bytes, prefix/suffix, mismatch
islands, frame allocation, instruction order, branches, symbolic calls,
relocations, data ownership and exact-peer gains/losses. Pareto summaries expose
tradeoffs. Byte distance is neither a proof nor a universal search objective.

Effective identities normalize only independently resolved relocation/same-CU
layout operands. Unknown targets retain their raw identity. **Effective equality
never grants FUNCTION_MATCH.** There is no batch size, compile quota, model tier,
task opening or supervisor permission. After about ten nonproductive reasoning
rounds, consider a new hypothesis family or meta-analysis; the tool does not stop
research. Return to cheap experiments when the strategy improves.

## Structural TU hypotheses

For declaration order, globals or peer context, use a small JSON replacement patch.
It identifies one current TU by hash; each `old` fragment must occur exactly once:

```json
{"source":"src/profile.c","base_sha256":"<from context/source identity>",
 "edits":[{"old":"exact existing text","new":"candidate text"}]}
```

```powershell
python tools/search.py create_profile candidates\context.json --patch
python tools/promote.py create_profile candidates\context.json --patch
```

History stores replacements, not another complete main.c. Exact peer bodies remain
protected. Header or cross-TU changes require a reviewed extension of the gate.

A unit-configuration promotion also replaces that TU's per-unit flags in
`evidence/units.json`, in the same journaled transaction (e.g. `--flags "[]"`). It
must keep every exact function, proven data/BSS owner and the link. Exact peers may be
re-spelled only when the promotion newly proves the TU's complete text contribution.

## Strict acceptance

Promotion freshly compiles the baseline and candidate in whole-TU context. It
requires exact target bytes/length, complete instruction decoding, every relocation
and independently identified direct target. Exact peers, their bodies, proved
data/BSS ownership and common allocations cannot regress. Previously unproved
storage must stay unchanged or become independently proved; BSS allocation must
stay unchanged for this one-TU operation.

A second clean build must reproduce code, storage, symbols and relocations. All
25 game units participate in an ordinary source link. The corruption, isolation
and transaction tests must pass. Inputs are checked again before publishing.
No oracle bytes feed compilation/linking. No binary patches, raw-code fallbacks,
guest-address dispatch, placement tricks or invented asm/attributes/volatile hacks.

```powershell
python tools/promote.py cycle_counter candidates\body.c --verify-only
python tools/promote.py --recover     # after an interrupted promotion
```

Publication uses an exclusive lock and a durable rollback journal. Readers fail
closed while a journal is pending. Failure restores both files; recovery refuses
to overwrite unrelated edits or interfere with a live promotion process.
`--verify-only` exercises the complete gate without publishing.

## Information map

- `src/`, `include/`: historical sources and actually used recovered headers.
- `third_party/`: required historical source/header closure, notices and hashes.
- `toolchain/`: locked setup metadata; tool binaries stay local and ignored.
- `evidence/`: oracle identity, 25 TU contexts and a few checked historical facts.
- `recovery.json`: **the single canonical recovery state**; never edit it by hand.
- `experiments/`: body/patch blobs, shared environments and compact observations.
- `build/`: SQLite evidence, objects, detailed proofs, libraries and diagnostic links.

The immutable executable is the raw evidence authority. A regenerable SQLite index
holds all 130,019 DIEs, file/line mappings, lexical scopes, location/range lists and
PE/COFF facts. Queries load one CU or record, not a 59 MB JSON document. Use
`context.py --raw/--lines/--globals` for more detail, or query individual records:

```powershell
python tools/evidence.py --die 0x1234
python tools/evidence.py --symbol _cycle_count
python tools/evidence.py --location 0x100
python tools/evidence.py --range 0x100
```

`tools/diag.py` is experimental search guidance, outside the proof context. It compiles
the whole TU and classifies each divergent basic block as source/structure, allocation
context, or layout tie. `--why` adds GCC dumps: branch predictions, IRA and bb-reorder
traces. Its buckets route hypotheses only; exact verification remains the sole criterion.

```powershell
python tools/diag.py my_strcmp --body candidates\x.c --why
python tools/diag.py --triage                 # every DIFFER function, canonical source
python tools/diag_test.py
```

`tools/pipeline.py` answers pass-level questions for last-mile functions, also outside the
proof context. `isolate` compiles the TU prelude plus one body, about 1 s instead of a whole TU.
Per-function passes behave the same, but peephole/DECL_UID state can differ, so confirm with
`diag.py`.

- `threads` lists every tree jump-threading event: the pass, and the threaded condition in
  that pass's input CFG. With `--class`/`--want`/`--forbid` it becomes a pass/fail fingerprint.
- `predict` breaks each branch into GCC's predictor heuristics, how they were combined, and
  the CFG facts that triggered them.
- `whatif` forces one condition at a time to a probability. It uses a patched cc1 copy under
  `build/diag/` and is diagnostic only.
- `stc` replays bb-reorder's trace heaps with an exact fibheap model, so key/tie hypotheses can
  be tested.

Probes, patched compilers and `--flag` never produce candidates.

```powershell
python tools/pipeline.py threads handle_player_collision_vector_2 --body candidates\x.c `
    --class "SUM=left_\d+ \+ right|right_\d+ \+ left" --class "EDGE=left_\d+ != right" `
    --want SUM@vrp2,dom2 --forbid EDGE
python tools/pipeline.py predict handle_player_collision_original --body candidates\x.c --lines 3299-3312
python tools/pipeline.py whatif load_character_bmp --body candidates\x.c 300 1000 3900
python tools/pipeline.py stc handle_player_collision_vector_2 --body candidates\x.c --key 28=-1200000
python tools/pipeline_test.py
```

After intentional proof-code/configuration changes, run
`python tools/verify.py --all --refresh`. It preserves every accepted exact function
and link closure, and refuses unpromoted source changes. Context/search presentation
changes do not require recovery-state synchronization. Git preserves exact file
bytes; no line-ending normalization changes pinned inputs on checkout.

## Compiler-steered matches

The strict gate proves emitted bytes. Several source forms can produce them.
Some accepted bodies use redundant guards that disappear during optimization.
Other choices affect operand order, neighboring functions or placement.
[The provenance records](evidence/observations.json) label these choices
`compiler-steered`. Use `context.py` to see the observations for a function.
The precise historical source and compiler mechanism can remain uncertain.
Keep those qualifications in the provenance record to preserve pinned C files.

[AGENTS.md](AGENTS.md) is the short working contract.
[MIGRATION.md](MIGRATION.md) contains the inventory, provenance and final audit.
Old path references in unchanged C comments refer to the retired archive.
