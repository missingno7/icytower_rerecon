# Historical reconstruction status (2026-12-12)

All **253 game functions** have strict `FUNCTION_MATCH` records in
[recovery.json](recovery.json). All **25 historical units** match their full
`.text` contributions after resolving relocations, including function order
and padding. The ordinary source link closes. No current match depends on an
equivalence certificate.

These results cover the game functions and their code sections. Full object
files, compilation units, vendor code, the executable and runtime identity
remain outside that proof. The verifier reads the original executable as data
and never runs it.

[Diagnosing the last few mismatches](MATCHING.md) explains how to reproduce
the timer failure and apply the same checks to other projects.

## Strict recovery of play

Round 157 in [the play history](experiments/game-main/play.jsonl) produced a
strict match for all 17,420 bytes of `play`. The promotion gate rebuilt it twice
and preserved the 251 prior exact functions and established storage. A full
`verify.py --all --refresh` reproduced 252 matches at this step. The old `play.json`
certificate is historical and no longer supplies the claim for this function.

The debug information names a local `drew`. The earlier body declared it
without using it. Separating
drawing from presentation with that flag recovered the control flow and stack
layout. Moving the replay-check return inside the XML path, handling the zero
key delay first, and placing `alpha_pos` after `rank_y` recovered the remaining
layout and initialization order. Round 156 still reversed a comparison at
`+0x101c` and `+0x1022`. A lower bound in the exit overlay loop and a repeated
cursor check changed GCC's choice of comparison operands. The compiler removed
both redundant tests. [The provenance record](evidence/observations.json)
lists the steering constructs. The exact output does not establish the
historical spelling of the C.

## Strict recovery of draw_frame

The earlier body tested the volatile `logic_count <= 11` twice. C bound the
following `else` to the inner test. With a stable count from 25 through 36,
the outer condition skipped the path to `custom.frame[10]`. Round 155 restored
one read per decision and expressed the four background stripe copies as a
descending loop to preserve the following function's code generation.

[The draw_frame history](experiments/game-main/draw_frame.jsonl) records
the remaining steps. Reasserting the standing pose after the vertical checks
and using the integer local `flip` for the sign of horizontal velocity kept
the x87 value live across the two comparisons and recovered all five frame
resets. A single reward check, the edge and offset guards, and a separate
clip coordinate recovered the sprite order and stack offsets.

Round 158 matched all 8,518 function bytes but changed `play` and
`do_replay_menu`. Round 159 used the source index for the descending
stripe copies. That recovered both neighbors and passed the strict
gate. The [intermediate timer certificate](evidence/equivalence/draw_frame_timer.json)
belongs to round 155 only. The strict result supersedes it.

Run `python tools/check_frame_paths.py` for an independent check of the signed
timer branches, loads and common sprite width read. It also checks the multiset
of resolved absolute data operands for both functions (720 in `play`, 234 in
`draw_frame`). To reproduce the old failure, pass
`--body experiments/bodies/9fb155ef6d8cd6847c038859ceaad34d490c2e9b51ff4f54d0803913ef4bdd89.c`.
The previous body has an extra timer read. This diagnostic grants no match credit.

## Whole text of main.c

All 82 functions matched individually while eight landed at incorrect relative
offsets. Moving definitions alone left the order unchanged. In
[`for_each_directory`](experiments/game-main/for_each_directory.jsonl), appending
the single wildcard character with `strncat` changed the call graph seen by
GCC before expansion. The helper retained its 109 bytes and moved from offset
24,256 to 25,184 after `startGameMusic`. All 64,834 bytes of the unit's text
then matched with zero unresolved text relocations. The count of one limits
the characters appended from the source string. The historical function still
assumes the directory and wildcard fit its buffer.

## Data

Every initialized `.data`/`.rdata` contribution is content-equal in all 25 units (after the
`gFLDADMutex` initializer promotion, commit 16be896). `.bss` layout is proven where BSS symbols
exist (main, custom, fld_adspot, menu, replay) and is zero-filled elsewhere. A sweep of original
DWARF globals against candidate commons found no other initializer gap.

## Vendor layer

The original was built from Allegro 4.4.1 sources with the same 114 C units we build (no assembly
units; 262 function declaration lines agree), plus logg (18 functions verified) and libogg/libvorbis
(same source versions; original objects were built by GCC 4.2.1). Allegro and Xiph function bodies
have not been compared against the original. Import differences: WS2_32 vs WSOCK32, regenerated
libpng3 import library.

## Runtime and prior equivalence evidence

The September 2026 runtime test followed the repair of the
`gFLDADMutex` initializer and covered an earlier build. This strict recovery
used static comparison and the diagnostic link. Neither executable was run.

The earlier `EQUIVALENT` tier and the certificates in `evidence/equivalence/`
remain available for historical analysis. The initial certificates for
`draw_frame` and `play` were published on 2026-09-28. The ordinary strict
gate replaced both records. See `tools/equivalence/` for the simulator and
`tests/test_equivalence.py` for the carry-over and certificate checks.
