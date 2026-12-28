import sys
sys.setrecursionlimit(10000)

def solve_one(U, raw_sets):
    full = (1 << U) - 1
    # Dedupe, drop empty, check feasibility.
    sets = list({s for s in raw_sets if s})
    union = 0
    for s in sets:
        union |= s
    if union != full:
        return -1
    # Drop dominated sets (subset of another).
    sets.sort(key=lambda s: -s.bit_count())
    kept = []
    for s in sets:
        if any(s | k == k for k in kept):
            continue
        kept.append(s)
    sets = kept
    if full in sets:
        return 1

    # Greedy upper bound (best of plain greedy and randomized-restart-free variants).
    def greedy(uncovered, pool):
        cnt = 0
        while uncovered:
            best = max(pool, key=lambda s: (s & uncovered).bit_count())
            gain = (best & uncovered).bit_count()
            if gain == 0:
                return 10 ** 9
            uncovered &= ~best
            cnt += 1
        return cnt

    best = greedy(full, sets)
    # Deterministic randomized greedy restarts to tighten the upper bound.
    import random as _random
    rng = _random.Random(1234567 + U * 131 + len(sets))
    for _ in range(60 if U >= 25 else 0):
        uncovered = full
        cnt = 0
        while uncovered:
            scored = sorted(sets, key=lambda s: -(s & uncovered).bit_count())[:4]
            pick = rng.choice(scored)
            if not (pick & uncovered):
                cnt = 10 ** 9
                break
            uncovered &= ~pick
            cnt += 1
        if cnt < best:
            best = cnt

    # Element -> indices of sets covering it.
    covering = [[] for _ in range(U)]
    for i, s in enumerate(sets):
        m = s
        while m:
            b = m & -m
            covering[b.bit_length() - 1].append(i)
            m ^= b

    # Packing lower bound: greedily pick uncovered elements no single set
    # covers two of; each needs a distinct set.
    def lower_bound(uncovered):
        # ceil bound
        max_gain = 0
        for s in sets:
            g = (s & uncovered).bit_count()
            if g > max_gain:
                max_gain = g
        if max_gain == 0:
            return 10 ** 9
        lb = -(-uncovered.bit_count() // max_gain)
        # packing bound, try elements with fewest covering sets first
        elems = []
        m = uncovered
        while m:
            b = m & -m
            elems.append(b.bit_length() - 1)
            m ^= b
        elems.sort(key=lambda e: len(covering[e]))
        blocked = 0
        pack = 0
        for e in elems:
            if (blocked >> e) & 1:
                continue
            pack += 1
            for i in covering[e]:
                blocked |= sets[i]
            if pack > lb:
                lb = pack
        # Fractional packing (LP dual) bound: raise element weights until a
        # covering set becomes tight; total weight lower-bounds the optimum.
        slack = [1.0] * len(sets)
        total = 0.0
        for e in elems:
            opts = covering[e]
            if not opts:
                continue
            delta = min(slack[i] for i in opts)
            if delta > 0:
                total += delta
                for i in opts:
                    slack[i] -= delta
        import math
        lb = max(lb, math.ceil(total - 1e-9))
        return lb

    seen = {}

    def dfs(uncovered, depth):
        nonlocal best
        if uncovered == 0:
            if depth < best:
                best = depth
            return
        if depth + 1 >= best:
            return
        prev = seen.get(uncovered)
        if prev is not None and prev <= depth:
            return
        seen[uncovered] = depth
        if depth + lower_bound(uncovered) >= best:
            return
        # Branch on uncovered element with fewest covering sets.
        m = uncovered
        branch_elem = -1
        branch_opts = None
        while m:
            b = m & -m
            e = b.bit_length() - 1
            opts = [i for i in covering[e] if sets[i] & uncovered]
            if branch_opts is None or len(opts) < len(branch_opts):
                branch_elem = e
                branch_opts = opts
                if len(opts) <= 2:
                    break
            m ^= b
        # Try sets covering the most uncovered first.
        branch_opts.sort(key=lambda i: -(sets[i] & uncovered).bit_count())
        for i in branch_opts:
            dfs(uncovered & ~sets[i], depth + 1)

    dfs(full, 0)
    return best

def main():
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return
    it = iter(data)
    t = next(it)
    out = []
    for _ in range(t):
        try:
            U = next(it); M = next(it)
        except StopIteration:
            break
        raw = []
        for _ in range(M):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            raw.append(mask)
        out.append(str(solve_one(U, raw)))
    sys.stdout.write("\n".join(out) + ("\n" if out else ""))

if __name__ == "__main__":
    main()
