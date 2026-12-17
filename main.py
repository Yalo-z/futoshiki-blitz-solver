# Futoshiki solver: candidate bitmasks, inequality bound propagation
# through empty cells, hidden singles, MRV branching.
# Reads the batch from /input/<id>.in, writes grids to /output/<id>.out.
# With no /input file (local sample check) reads stdin, writes stdout.
import os
import sys

# 256-entry tables over candidate masks (bit v-1 set = value v possible).
POPCNT = [bin(m).count("1") for m in range(256)]
MIN_BIT = [0] * 256
MAX_BIT = [0] * 256
BITS = [()] * 256
for _m in range(1, 256):
    _lo = (_m & -_m).bit_length() - 1
    _hi = _m.bit_length() - 1
    MIN_BIT[_m] = _lo
    MAX_BIT[_m] = _hi
    BITS[_m] = tuple(1 << b for b in range(8) if _m >> b & 1)
# STRICT_GT[m]: values above m's smallest candidate (a cell that must
# exceed this one); STRICT_LT[m]: values below m's largest candidate.
STRICT_GT = [0] * 256
STRICT_LT = [0] * 256
for _m in range(1, 256):
    STRICT_GT[_m] = 255 ^ ((1 << (MIN_BIT[_m] + 1)) - 1)
    STRICT_LT[_m] = (1 << MAX_BIT[_m]) - 1


def solve_one(n, grid, ineqs):
    nn = n * n
    full = (1 << n) - 1
    peers = []
    for i in range(nn):
        r, c = divmod(i, n)
        peers.append(tuple(
            [r * n + k for k in range(n) if k != c]
            + [k * n + c for k in range(n) if k != r]
        ))
    gt_adj = [[] for _ in range(nn)]  # gt_adj[u]: cells that must exceed u
    lt_adj = [[] for _ in range(nn)]  # lt_adj[v]: cells that must be below v
    for a, b in ineqs:
        gt_adj[a].append(b)
        lt_adj[b].append(a)
    gt_adj = [tuple(x) for x in gt_adj]
    lt_adj = [tuple(x) for x in lt_adj]
    degree = [len(gt_adj[i]) + len(lt_adj[i]) for i in range(nn)]
    units = [tuple(r * n + k for k in range(n)) for r in range(n)]
    units += [tuple(k * n + c for k in range(n)) for c in range(n)]

    popcnt = POPCNT
    strict_gt = STRICT_GT
    strict_lt = STRICT_LT
    bits_of = BITS

    def propagate(cand, stack, settled):
        # Drain changed cells; when the queue empties, scan units for
        # hidden singles and repeat if any cell narrowed.
        while True:
            while stack:
                u = stack.pop()
                m = cand[u]
                if m == 0:
                    return False
                if m & (m - 1) == 0:
                    if not settled[u]:
                        settled[u] = 1
                        keep = ~m
                        for p in peers[u]:
                            pm = cand[p]
                            if pm & m:
                                pm &= keep
                                if pm == 0:
                                    return False
                                cand[p] = pm
                                stack.append(p)
                for v in gt_adj[u]:
                    vm = cand[v]
                    nm = vm & strict_gt[m]
                    if nm != vm:
                        if nm == 0:
                            return False
                        cand[v] = nm
                        stack.append(v)
                for w in lt_adj[u]:
                    wm = cand[w]
                    nm = wm & strict_lt[m]
                    if nm != wm:
                        if nm == 0:
                            return False
                        cand[w] = nm
                        stack.append(w)
            narrowed = False
            for unit in units:
                once = 0
                twice = 0
                fixed = 0
                for i in unit:
                    m = cand[i]
                    twice |= once & m
                    once |= m
                    if m & (m - 1) == 0:
                        fixed |= m
                if once != full:
                    return False
                uniq = once & ~twice & ~fixed
                while uniq:
                    bit = uniq & -uniq
                    uniq ^= bit
                    for i in unit:
                        if cand[i] & bit:
                            if cand[i] != bit:
                                cand[i] = bit
                                stack.append(i)
                                narrowed = True
                            break
                    else:
                        return False
            if not narrowed:
                return True

    def dfs(cand, settled):
        best = -1
        best_cnt = 9
        best_deg = -1
        for i in range(nn):
            cnt = popcnt[cand[i]]
            if 1 < cnt < best_cnt or (cnt == best_cnt and degree[i] > best_deg):
                best = i
                best_cnt = cnt
                best_deg = degree[i]
                if cnt == 2 and best_deg >= 4:
                    break
        if best < 0:
            return cand
        for bit in bits_of[cand[best]]:
            nxt = cand.copy()
            nxt[best] = bit
            nsettled = bytearray(settled)
            if propagate(nxt, [best], nsettled):
                got = dfs(nxt, nsettled)
                if got is not None:
                    return got
        return None

    cand = [full] * nn
    for i, v in enumerate(grid):
        if v:
            cand[i] = 1 << (v - 1)
    settled = bytearray(nn)
    # Only givens and inequality endpoints can narrow anything first;
    # seeding the queue with just those skips a full-board no-op pass.
    seed = [i for i, v in enumerate(grid) if v]
    seed += [i for i in range(nn) if degree[i]]
    if not propagate(cand, seed, settled):
        return None
    solved = dfs(cand, settled)
    if solved is None:
        return None
    return [MIN_BIT[m] + 1 for m in solved]


def run(data):
    nums = list(map(int, data.split()))
    pos = 0
    t = nums[pos]
    pos += 1
    out = []
    for _ in range(t):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        solved = solve_one(n, grid, ineqs)
        for r in range(n):
            out.append(" ".join(map(str, solved[r * n:(r + 1) * n])))
    return "\n".join(out) + "\n"


def main():
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = names[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        result = run(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as fh:
            fh.write(result)
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
