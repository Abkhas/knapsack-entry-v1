import os
from bisect import bisect_right

# 0/1 knapsack, exact, per-case dispatch:
#   all usable items fit -> sum of values
#   n <= 30: Pareto frontier when min(W, total value) is small (the
#     frontier is then provably small); meet-in-the-middle otherwise.
#     The frontier can EXPLODE when values are near-proportional to
#     weights and W is huge (a near-linear cloud of subset points is
#     almost all Pareto-optimal: ~2^n pairs, gigabytes) -- MITM is
#     bounded (~2^(n/2) subsets) and always safe for n <= 30.
#   n > 30: Pareto frontier of (weight, value) pairs, built item by
#     item. Safe here because the bounds guarantee min(W, total value)
#     is small (n*W <= 2M or n*total value <= 2M) or the case is all-fit.
#     When W is small and n is large, first keep only the top
#     floor(W/w) values per weight w: at most that many items of one
#     weight can ever be taken, so a dropped item can always be swapped
#     for a kept one of the same weight and >= value.
# Reads the single /input/<id>.in, writes /output/<id>.out.


def frontier(items, W, tot_v):
    ws = [0]
    vs = [0]
    for w, v in items:
        lim = W - w
        k = bisect_right(ws, lim)
        sw = [x + w for x in ws[:k]]
        sv = [y + v for y in vs[:k]]
        nws = []
        nvs = []
        best = -1
        i = 0
        j = 0
        n1 = len(ws)
        while i < n1 or j < k:
            if j >= k or (i < n1 and ws[i] < sw[j]):
                cw = ws[i]
                cv = vs[i]
                i += 1
            elif i >= n1 or sw[j] < ws[i]:
                cw = sw[j]
                cv = sv[j]
                j += 1
            else:  # equal weight: keep the larger value
                cw = ws[i]
                cv = vs[i] if vs[i] >= sv[j] else sv[j]
                i += 1
                j += 1
            if cv > best:
                best = cv
                nws.append(cw)
                nvs.append(cv)
        ws = nws
        vs = nvs
        if best >= tot_v:  # cannot do better than every usable value
            break
    return vs[-1] if vs else 0


def mitm(items, W):
    n = len(items)
    h = n // 2
    A = items[:h]
    B = items[h:]
    subs_a = [(0, 0)]
    for w, v in A:
        subs_a += [(a + w, b + v) for a, b in subs_a if a + w <= W]
    subs_a.sort(key=lambda p: (p[0], -p[1]))
    aw = []
    av = []
    best = -1
    for a, b in subs_a:
        if b > best:
            best = b
            aw.append(a)
            av.append(b)
    subs_b = [(0, 0)]
    for w, v in B:
        subs_b += [(a + w, b + v) for a, b in subs_b if a + w <= W]
    ans = 0
    for bw, bv in subs_b:
        i = bisect_right(aw, W - bw) - 1
        if i >= 0:
            t = bv + av[i]
            if t > ans:
                ans = t
    return ans


def group_by_weight(items, W):
    items = sorted(items, key=lambda t: (t[0], -t[1]))
    out = []
    i = 0
    n = len(items)
    while i < n:
        w = items[i][0]
        lim = W // w
        j = i
        while j < n and items[j][0] == w and j - i < lim:
            out.append(items[j])
            j += 1
        while j < n and items[j][0] == w:
            j += 1
        i = j
    return out


def solve_case(items, W, tot_v):
    n = len(items)
    if n == 0:
        return 0
    if n <= 30:
        bound = W if W < tot_v else tot_v
        if bound <= 20000:
            return frontier(items, W, tot_v)
        return mitm(items, W)
    if W <= 2000 and n >= 300:
        items = group_by_weight(items, W)
    return frontier(items, W, tot_v)


def main():
    in_name = None
    for name in os.listdir('/input'):
        if name.endswith('.in'):
            in_name = name
            break
    if in_name is None:
        raise SystemExit('no .in file in /input')
    case_id = in_name[:-3]
    with open('/input/' + in_name, 'rb') as f:
        data = f.read()
    nums = list(map(int, data.split()))
    p = 0
    T = nums[p]
    p += 1
    out = []
    for _ in range(T):
        N = nums[p]
        W = nums[p + 1]
        p += 2
        items = []
        tot_w = 0
        tot_v = 0
        for _ in range(N):
            w = nums[p]
            v = nums[p + 1]
            p += 2
            if w <= W and v > 0:
                items.append((w, v))
                tot_w += w
                tot_v += v
        if tot_w <= W:
            out.append(str(tot_v))
            continue
        if not items:
            out.append('0')
            continue
        out.append(str(solve_case(items, W, tot_v)))
    os.makedirs('/output', exist_ok=True)
    with open('/output/' + case_id + '.out', 'w') as f:
        f.write('\n'.join(out))
        f.write('\n')


if __name__ == '__main__':
    main()
