# Diagnosing the last few mismatches

Use the smallest observation that distinguishes two explanations. Rebuild the
full translation unit (TU) for each comparison. These examples use the
[locked i386 TDM-GCC 4.4.1 build](toolchain/README.md) at commit `d9f72e3`.
The method transfers to other toolchains. The register, ordering and layout
effects need fresh controls on each target.

| Observation | First check | What would rule out the proposed fix? |
|---|---|---|
| A simulation agrees on most paths | Compare counts by resolved address, then trace both successors of each suspect branch | A missing read, a different leaf or a different join |
| A named local appears unused | Find the operation it could separate into two phases | The proposed value cannot reach its consumer or changes an early return |
| Two bytes differ in a loop | Read the comparison and its flag consumer together | Different signedness, equality case or branch destination |
| The target matches and a neighbor changes | Keep both source variants and compare the entire TU | Any lost exact peer or storage owner |
| Every function matches and the section differs | Tabulate actual minus expected start offsets and inspect gaps | A moved function, extra code, unresolved fixup or different fill |

## Check what the simulator skipped

The [earlier certificate](evidence/equivalence/draw_frame.json) records
`simulation.unverified_skipped`. Its explanation of the remaining differences
missed an idle animation path. Even a complete list of referenced symbols
would have hidden the extra use of one symbol.

After excluding the map override, the old [body](experiments/bodies/9fb155ef6d8cd6847c038859ceaad34d490c2e9b51ff4f54d0803913ef4bdd89.c)
parsed as follows. Braces make C's nearest-unmatched-`if` rule visible.

```c
if (logic_count <= 11) {
    if (logic_count <= 11) {
        customFrame = custom.frame[9];
    } else if (logic_count > 24) {
        if (logic_count <= 36) customFrame = custom.frame[10];
    }
}
```

With a stable count of 25, the first test fails and skips the entire block.
The oracle selects frame 10. Follow signed comparisons from each load to the
next load or sprite selection, then check that all leaves reach the same
sprite width read. Each column of tests below consumes a **fresh volatile
read** when reached. A dash means that read must be absent.

| First read | Second read | Third read | Selection | Stable boundary examples |
|---|---|---|---|---|
| ≤ 11 | — | — | Frame 9 | 11 |
| > 11 | ≤ 24 | — | Retain current sprite | 12, 24 |
| > 11 | > 24 | ≤ 36 | Frame 10 | 25, 36 |
| > 11 | > 24 | > 36 | Retain current sprite | 37 |

A snapshot for the whole cascade would pass every stable example. A read
sequence of 24, 25, 25 distinguishes it from the original, which selects
frame 10. The accepted body holds only the first sample in `flip`.

Run the [static diagnostic](tools/check_frame_paths.py) from a configured
historical checkout. The second command deliberately exercises a rejected
input and should exit nonzero.

```powershell
python tools/check_frame_paths.py
python tools/check_frame_paths.py --body experiments/bodies/9fb155ef6d8cd6847c038859ceaad34d490c2e9b51ff4f54d0803913ef4bdd89.c
```

The accepted body has 234 absolute data references and the expected tree.
The old one has 235 and two comparisons against 11. The unchanged `play`
control has 720 in both builds. These are counts of static operands. Equal
counts alone say nothing about execution order or reachability. This check
uses the verifier's bindings and contributes no strict match credit.

## Recover the role of a local before tuning register allocation

In [play rounds 156–157](experiments/game-main/play.jsonl), DWARF named
`drew`. The previous reconstruction declared it and left it unused. Ask what
event the flag records and which operations depend on that event. Here the
drawing decision sets a flag, and presentation consumes it.

```c
drew = 0;
if (!quit && someCounter % ffstep == 0) {
    draw_frame(swap_screen);
    drew = 1;
}
if (drew) { /* presentation */ }
```

Check the two paths that skip drawing as well as the one that presents.
The reconstruction also put the replay-check return inside the XML path,
handled zero key delay first and moved `alpha_pos` after `rank_y`. This
recovered the frame layout and initial store order. The remaining bytes at
`+0x101c` and `+0x1022` described **one decision**. Swapping the operands
of a signed comparison and reversing its relation can preserve the predicate.
Check both successor blocks, including the equality case, before changing it.

A redundant lower bound in the exit overlay loop and a repeated cursor
condition changed the emitted operand order. Neither added a machine test.
The loop starts at zero and advances by two to 640. Establish that kind of
invariant before trying a redundant guard. Check for side effects, aliasing,
overflow and volatile accesses. The earlier timer failure shows the risk.
The [steering record](evidence/observations.json) distinguishes the observed
output from assumptions about GCC's internal numbering and the author's C.

## Keep variants that agree locally and differ elsewhere

[draw_frame rounds 155–159](experiments/game-main/draw_frame.jsonl)
separated the timer repair from x87 value lifetime, reset stores and spill
slots. An integer sign result in `flip` allowed reuse of horizontal speed.
Reasserting the standing pose after the vertical checks recovered the fifth
static frame clear. Count stores and inspect their predecessors separately.
Five static stores do not mean five executions per frame.

Round 158 matched all 8,518 target bytes and disturbed `play` and
`do_replay_menu`. Both stripe loops below copy the same four elements in
the same order. The **final index** differs (0 versus −1). Here the next
loop reinitializes it. Check that assumption before reusing this transformation.

```c
/* Round 158 */
for (ls = 4; ls > 0; ls--) bg_stripe_ids[ls] = bg_stripe_ids[ls - 1];
/* Round 159 */
for (ls = 3; ls >= 0; --ls) bg_stripe_ids[ls + 1] = bg_stripe_ids[ls];
```

Only the second form preserved both neighbors. Group candidates by target
output for diagnosis, then subdivide by peer results, relocations, storage
and relative layout before discarding duplicates.

## Check placement separately

With all 82 functions exact in `main.c`, eight starts were displaced.
[Moving definitions](experiments/game-main/for_each_directory.jsonl) left
the order unchanged. Changing the single-character append from `strcat` to
`strncat` with count one changed the external call visible before expansion.
The helper still emitted the same 109 bytes, now at offset 25,184 instead of
24,256. The count limits source characters appended. Both forms require
sufficient destination space.

The [comparator](tools/compare.py) checks the section's logical length,
relative starts, extra functions, unresolved relocations and every resolved
byte including inter-function padding. COFF file alignment lies outside this
span. This established all 64,834 bytes of this TU's text. See
[the proof boundaries](FREEZE.md) for what remains open.

## Record a reusable experiment

In the [scratch workflow](README.md#work-on-a-function), record a parent,
one change, a predicted observation and a falsifier. Keep a passing control
and a known failing case when extending diagnostics. For example, predict
that changing the loop index preserves every target byte and restores both
neighbors. Reject on any differing target byte, lost peer or storage change.
Report the toolchain, profile, TU, source identity and limits of the result.
Use the normal fresh promotion gate for acceptance.
