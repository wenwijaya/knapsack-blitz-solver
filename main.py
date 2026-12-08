"""0/1 knapsack blitz: an exact solver, fast on every bounded case.

Reads the batch from MAKEFUN_INPUT_DIR (default /input), writes one answer
per case to MAKEFUN_OUTPUT_DIR (default /output). Python 3.13 stdlib only.

Per case it drops items that can never help (weight > W, value 0), answers
the total value at once when everything fits, and otherwise picks the
cheapest of three exact methods by estimated cost:

  * a SWAR-packed capacity DP (one Python int holds a whole dp row, one
    lane per capacity, lane-wise max through the guard-bit trick),
  * a SWAR-packed value DP (one int holds min weight per value, 64-bit
    lanes, lane-wise min through the same guard-bit trick),
  * meet-in-the-middle for small n with huge W and total value.

The choice is per case, so a case only needs to be cheap under one of the
four bounds the bounty guarantees.
"""

import os
from bisect import bisect_right

INF64 = 1 << 60


def _cap_dp(items, W, L):
    """Max value, dp over capacities 0..W packed into one int.

    Lane c holds the best value with total weight at most c. Lane width L
    is chosen so a lane value plus any single item value never reaches the
    guard bit at the top of its lane.
    """
    lanes = W + 1
    unit = ((1 << (lanes * L)) - 1) // ((1 << L) - 1)
    guard = unit << (L - 1)
    full = (1 << L) - 1
    mask = unit * full
    dp = 0
    cache = {}
    for w, v in items:
        su = cache.get(w)
        if su is None:
            su = unit & ~((1 << (w * L)) - 1)
            cache[w] = su
        added = ((dp << (w * L)) + v * su) & mask
        t = ((dp | guard) - added) & guard
        m = (t >> (L - 1)) * full
        dp = (dp & m) | (added & ~m)
    return (dp >> (W * L)) & ((1 << (L - 1)) - 1)


def _val_dp(items, W, TV):
    """Min weight, dp over values 0..TV packed into one int.

    Lane v holds the least weight reaching exactly value v (INF if
    unreachable). 64-bit lanes; a lane value plus any single item weight
    stays far below the guard bit at position 63.
    """
    lanes = TV + 1
    unit = ((1 << (lanes * 64)) - 1) // ((1 << 64) - 1)
    guard = unit << 63
    full = (1 << 64) - 1
    mask = unit * full
    dp = INF64 * (unit & ~1)
    cache = {}
    for w, v in items:
        pair = cache.get(v)
        if pair is None:
            low_mask = (1 << (v * 64)) - 1
            pair = (unit & ~low_mask, unit & low_mask)
            cache[v] = pair
        su, low = pair
        added = ((dp << (v * 64)) + w * su + INF64 * low) & mask
        t = ((added | guard) - dp) & guard
        m = (t >> 63) * full
        dp = (dp & m) | (added & ~m)
    raw = dp.to_bytes(8 * lanes, "little")
    q = memoryview(raw).cast("Q")
    for vi in range(lanes - 1, -1, -1):
        if q[vi] <= W:
            return vi
    return 0


def _mitm(items, W):
    """Meet in the middle: enumerate both halves, Pareto-prune one."""
    n = len(items)
    h = n // 2
    first = items[:h]
    second = items[h:]
    subs = [(0, 0)]
    for w, v in first:
        subs += [(sw + w, sv + v) for sw, sv in subs if sw + w <= W]
    subs.sort()
    ws = []
    vs = []
    best = -1
    for sw, sv in subs:
        if sv > best:
            best = sv
            ws.append(sw)
            vs.append(sv)
    ans = 0
    subs2 = [(0, 0)]
    for w, v in second:
        subs2 += [(sw + w, sv + v) for sw, sv in subs2 if sw + w <= W]
    for sw, sv in subs2:
        j = bisect_right(ws, W - sw) - 1
        if j >= 0:
            tot = sv + vs[j]
            if tot > ans:
                ans = tot
    return ans


def _solve_case(items, W):
    n = len(items)
    if n == 0:
        return 0
    tw = 0
    tv = 0
    maxv = 0
    for w, v in items:
        tw += w
        tv += v
        if v > maxv:
            maxv = v
    if tw <= W:
        return tv
    lane = (tv + maxv).bit_length() + 1
    cap_cost = n * (W + 1) * lane
    val_cost = n * (tv + 1) * 64
    # Guard: a DP whose packed int would exceed 32 MiB of bits can never be
    # the right pick on a case meeting the bounty's bounds (there the
    # cheapest method stays under ~16 MiB); price it out of the choice so
    # a malformed case degrades to the smaller method or meet-in-the-middle
    # instead of trying to allocate a giant int.
    if (W + 1) * lane > (1 << 28):
        cap_cost += 10 ** 30
    if (tv + 1) * 64 > (1 << 28):
        val_cost += 10 ** 30
    if n <= 32:
        h = (n + 1) // 2
        mitm_cost = 150 * ((1 << h) + (1 << (n - h)))
        if mitm_cost <= cap_cost and mitm_cost <= val_cost:
            return _mitm(items, W)
    if cap_cost <= val_cost:
        return _cap_dp(items, W, lane)
    return _val_dp(items, W, tv)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    names = sorted(os.listdir(in_dir))
    in_path = os.path.join(in_dir, names[0])
    with open(in_path, "rb") as f:
        data = f.read()
    nums = list(map(int, data.split()))
    pos = 1
    t = nums[0]
    out_lines = []
    for _ in range(t):
        n = nums[pos]
        W = nums[pos + 1]
        pos += 2
        items = []
        for _ in range(n):
            w = nums[pos]
            v = nums[pos + 1]
            pos += 2
            if w <= W and v > 0:
                items.append((w, v))
        out_lines.append(str(_solve_case(items, W)))
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(names[0])[0]
    out_path = os.path.join(out_dir, stem + ".out")
    with open(out_path, "w", encoding="ascii", newline="\n") as f:
        f.write("\n".join(out_lines))
        f.write("\n")


if __name__ == "__main__":
    main()
