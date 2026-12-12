"""Independent diagnostic for the two frames. No execution or match credit.

Count references by resolved absolute data address, even in blocks skipped by
the simulator. Compare the idle sprite decision tree including volatile reads.
Run without arguments for the current TU, or --body FILE for a draw_frame body.
"""
import argparse
import re
from collections import Counter
from pathlib import Path

from binary import Binary
from common import ANALYSIS, ORACLE
from instructions import decode
from scratch import fragment, materialized
from verify import fresh


def timer_tree(code, targets, timer):
    """Recognize the signed cmp/jle or cmp/jg cascade, independent of layout.

    Each internal node is a separate read, with <= and > successors. Leaves
    either retain the current sprite or load a slot before the shared width load.
    """
    index = {x['address']: i for i, x in enumerate(code)}

    def operand(i):
        return code[i]['assembly'].split(None, 1)[1]

    def destination(i):
        return index[int(operand(i).split()[0], 16)]

    def follow(i):
        return destination(i) if code[i]['mnemonic'] == 'jmp' else i

    def threshold(i):
        reg = operand(i).split(',')[-1]
        imm, source = operand(i + 1).split(',')
        if code[i + 1]['mnemonic'] != 'cmp' or source != reg or not imm.startswith('$'):
            raise ValueError('Unrecognized timer comparison')
        return int(imm[1:], 0)

    joins = set()

    def walk(i, depth):
        if depth > 5:
            raise ValueError('Unexpected timer path depth')
        i = follow(i)
        addr = targets.get(code[i]['address'])
        if code[i]['mnemonic'] != 'mov':
            raise ValueError('Expected a timer, frame or width load')
        if addr == timer:
            limit = threshold(i)
            kind = code[i + 2]['mnemonic']
            if kind not in ('jg', 'jle'):
                raise ValueError('Expected a signed timer branch')
            taken, fall = destination(i + 2), i + 3
            low, high = (taken, fall) if kind == 'jle' else (fall, taken)
            return limit, walk(low, depth + 1), walk(high, depth + 1)
        if addr is not None:
            if not operand(i).endswith(',%edx'):
                raise ValueError('Unexpected sprite register')
            i = follow(i + 1)
        if code[i]['mnemonic'] != 'mov' or operand(i) != '(%edx),%eax':
            raise ValueError('Missing shared sprite width load')
        joins.add(i)
        return hex(addr) if addr is not None else 'retain'

    starts = [i for i, row in enumerate(code) if targets.get(row['address']) == timer
              and row['mnemonic'] == 'mov' and code[i + 1]['mnemonic'] == 'cmp'
              and threshold(i) == 11]
    if len(starts) != 1:
        raise ValueError(f'Expected one timer comparison against 11, found {len(starts)}')
    result = walk(starts[0], 0)
    if len(joins) != 1:
        raise ValueError('Timer paths do not rejoin at the same width load')
    return result


def check(report):
    image = Binary(ORACLE)
    regions = [range(image.image_base + s['rva'], image.image_base + s['rva'] + s['virtual_size'])
               for s in image.sections if s['name'] in ('.data', '.rdata', '.bss', '.idata')]
    ok = True
    for name in ('play', 'draw_frame'):
        fn = next(f for f in report['functions'] if f['name'] == name)
        original = decode(ORACLE, ANALYSIS, fn['va'], fn['va'] + fn['original_size'])
        candidate = fn['instructions']
        # The oracle spells absolute addresses as hex operands. The object
        # carries DIR32 relocations whose targets the verifier already resolved.
        expected = {}
        for row in original:
            for literal in re.findall(r'0x[0-9a-f]+', row['assembly'].split('<')[0]):
                value = int(literal, 16)
                if any(value in region for region in regions):
                    if row['address'] in expected:
                        raise ValueError('Ambiguous absolute operands')
                    expected[row['address']] = value
        relocs = {r['offset']: r for r in fn['relocations'] if r['type'] == 6}
        observed = {}
        for row in candidate:
            start = row['address']
            for pos in range(start, start + len(row['bytes']) // 2):
                if pos in relocs:
                    if start in observed or relocs[pos]['target_va'] is None:
                        raise ValueError('Ambiguous or unresolved data reference')
                    observed[start] = relocs[pos]['target_va']
        if len(observed) != len(relocs):
            raise ValueError('Unaccounted DIR32 relocation')
        a, b = Counter(expected.values()), Counter(observed.values())
        print(name, 'absolute data references', len(expected), 'original,', len(observed), 'candidate')
        if a != b:
            print('Missing', a - b, 'extra', b - a)
            ok = False
        if name == 'draw_frame':
            timer, = {r['target_va'] for r in relocs.values() if r['symbol'] == '_logic_count'}
            tree = timer_tree(original, expected, timer)
            print('Original timer tree', tree)
            other = timer_tree(candidate, observed, timer)
            print('Candidate timer tree', other)
            ok = ok and tree == other
    return ok


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--body', type=Path)
    args = parser.parse_args()
    body = fragment(args.body, 'draw_frame') if args.body else None
    with materialized('game-main', 'draw_frame', body) as root:
        result = fresh('game-main', root / 'output', root)
        try:
            valid = check(result)
        except ValueError as exc:
            raise SystemExit(f'Frame path diagnostic failed. {exc}') from exc
        if not valid:
            raise SystemExit('Frame path diagnostic failed')
