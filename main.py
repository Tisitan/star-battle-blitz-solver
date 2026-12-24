"""Exact Star Battle solver. Bit i represents cell divmod(i, n)."""

import os


geometry = {}
# Six is divisible by every quota. A score below six means too few cells.
rank = [None] + [[6 * i // k for i in range(197)] for k in range(1, 4)]
# With the same number of cells per missing star, a compact region
# tends to have fewer ways to separate the stars than a straight line.
region_rank = [None] + [
    [0 if i < k else max(6, 6 * i // k - (k - 1)) for i in range(197)]
    for k in range(1, 4)
]


def setup(n):
    board = (1 << (n * n)) - 1
    rows = [((1 << n) - 1) << (i * n) for i in range(n)]
    left = sum(1 << (i * n) for i in range(n))
    cols = [left << i for i in range(n)]
    clear = []
    cells = []
    for i in range(n * n):
        y, x = divmod(i, n)
        cells.append((1 << i, n + y, 2 * n + x))
        line = ((1 << min(n, x + 2)) - (1 << max(0, x - 1))) << (n * y)
        clear.append(board & ~(line | line << n | line >> n))
    geometry[n] = rows + cols, cells, clear


def solve(n, s, labels):
    # At the minimum size the only two placements are top-bottom reflections.
    if n == 4 * s:
        stripe = sum(1 << (2 * x) for x in range(s))
        starts = [y * n + (y < 2 * s) + (y % 2) * 2 * s for y in range(n)]
        counts = [0] * n
        for i in starts:
            for x in range(i, i + 2 * s, 2):
                counts[labels[x]] += 1
        if counts != [s] * n:
            starts = [(n - 1 - y) * n + i % n for y, i in enumerate(starts)]
        return sum(stripe << i for i in starts)

    if n not in geometry:
        setup(n)
    lines, cells, clear = geometry[n]
    board = (1 << (n * n)) - 1
    groups = [0] * n
    units = []
    for region, (bit, row, col) in zip(labels, cells):
        units.append((region, row, col))
        groups[region] |= bit

    order = sorted(range(n), key=lambda j: groups[j].bit_count())
    if s == 1:
        # A single star completes all three units at once.
        all_units = [groups[j] for j in order] + lines
        groups.extend(lines)

        def place(free, stars):
            best = 200
            for group in all_units:
                cells = group & free
                if not cells:
                    if not group & stars:
                        return 0
                elif (count := cells.bit_count()) < best:
                    best = count
                    mask = cells
                    if count == 1:
                        break
            if best == 200:
                return stars
            while mask:
                bit = mask & -mask
                i = bit.bit_length() - 1
                r, y, x = units[i]
                avail = free & clear[i] & ~(groups[r] | groups[y] | groups[x])
                result = place(avail, stars | bit)
                if result:
                    return result
                mask -= bit
            return 0

        answer = place(board, 0)
        del place
        return answer

    scan = [(j, groups[j], region_rank) for j in order]
    scan.extend((j, g, rank) for j, g in enumerate(lines, n))
    outside = [board ^ g for g in groups + lines]

    # Only enumerate patterns for the chosen unit. Reuse them across siblings
    # even when the rest of the board has changed.
    patterns = [None, {}, {}, {}]

    def options(mask, k):
        result = []
        a = mask
        while a.bit_count() >= k:
            x = a & -a
            a -= x
            i = x.bit_length() - 1
            if k == 1:
                result.append((x, clear[i], units[i]))
                continue
            b = a & clear[i]
            while b.bit_count() >= k - 1:
                y = b & -b
                b -= y
                j = y.bit_length() - 1
                if k == 2:
                    result.append((x | y, clear[i] & clear[j], units[i] + units[j]))
                    continue
                c = b & clear[j]
                while c:
                    z = c & -c
                    c -= z
                    h = z.bit_length() - 1
                    result.append((x | y | z, clear[i] & clear[j] & clear[h],
                                   units[i] + units[j] + units[h]))
        # For triples prefer spreading the stars across more units. For
        # pairs try the pattern blocking the most neighboring cells first.
        if len(result) > 1:
            if k == 3:
                result.sort(key=lambda p: -len(set(p[2])))
            elif k == 2:
                result.sort(key=lambda p: p[1].bit_count())
        patterns[k][mask] = result
        return result

    def search(free, stars, need):
        best = 2000
        for j, group, scores in scan:
            k = need[j]
            if not k:
                continue
            cells = free & group
            score = scores[k][cells.bit_count()]
            if score < best:
                if score < 6:
                    return 0
                best = score
                mask = cells
                required = k
                # Branch immediately on a very tight unit. Any contradiction
                # in the unscanned suffix remains a contradiction in its children.
                if score <= 9:
                    break
        if best == 2000:
            return stars

        choices = patterns[required].get(mask)
        if choices is None:
            choices = options(mask, required)
        for bits, keep, affected in choices:
            avail = free & keep
            remain = need.copy()
            # Repeated indices count multiple stars in the same unit.
            for j in affected:
                left = remain[j] - 1
                remain[j] = left
                if left <= 0:
                    if left < 0:
                        break
                    avail &= outside[j]
            else:
                result = search(avail, stars | bits, remain)
                if result:
                    return result
        return 0

    answer = search(board, 0, [s] * (3 * n))
    # Break the recursive closure's cycle and release its per-puzzle cache.
    del search
    return answer


def batch(data):
    tokens = data.split()
    number = {str(i).encode(): i for i in range(15)}
    values = list(map(number.__getitem__, tokens[1:]))
    pos = 0
    lines = []
    for _ in range(int(tokens[0])):
        n, s = values[pos:pos + 2]
        end = pos + 2 + n * n
        stars = solve(n, s, values[pos + 2:end])
        pos = end
        bits = bin(stars)[2:].zfill(n * n)[::-1]
        lines.extend(bits[i:i + n] for i in range(0, n * n, n))
    return '\n'.join(lines).replace('0', '.').replace('1', '*') + '\n'


if __name__ == '__main__':
    src = os.getenv('MAKEFUN_INPUT_DIR', '/input')
    dst = os.getenv('MAKEFUN_OUTPUT_DIR', '/output')
    name, = os.listdir(src)
    with open(src + '/' + name, 'rb') as f:
        answer = batch(f.read())
    with open(dst + '/' + name[:-3] + '.out', 'w') as f:
        f.write(answer)
