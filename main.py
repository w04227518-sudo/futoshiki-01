import os
import sys


def propagate(dom, peers, lt, gt, full, queue):
    inq = bytearray(len(dom))
    for i in queue:
        inq[i] = 1
    head = 0
    while head < len(queue):
        i = queue[head]
        head += 1
        inq[i] = 0
        d = dom[i]
        if d == 0:
            return False
        if d & (d - 1) == 0:
            for p in peers[i]:
                if dom[p] & d:
                    nd = dom[p] & ~d
                    if nd == 0:
                        return False
                    dom[p] = nd
                    if not inq[p]:
                        inq[p] = 1
                        queue.append(p)
        lo = (d & -d).bit_length()
        hi = d.bit_length()
        keep_above = full ^ ((1 << lo) - 1)
        for j in lt[i]:
            if dom[j] & ~keep_above:
                nd = dom[j] & keep_above
                if nd == 0:
                    return False
                dom[j] = nd
                if not inq[j]:
                    inq[j] = 1
                    queue.append(j)
        keep_below = (1 << (hi - 1)) - 1
        for j in gt[i]:
            if dom[j] & ~keep_below:
                nd = dom[j] & keep_below
                if nd == 0:
                    return False
                dom[j] = nd
                if not inq[j]:
                    inq[j] = 1
                    queue.append(j)
    return True


def search(dom, peers, lt, gt, full):
    best = -1
    best_count = 99
    for i, d in enumerate(dom):
        c = d.bit_count()
        if 1 < c < best_count:
            best_count = c
            best = i
            if c == 2:
                break
    if best < 0:
        return dom
    d = dom[best]
    while d:
        bit = d & -d
        d ^= bit
        nd = dom[:]
        nd[best] = bit
        if propagate(nd, peers, lt, gt, full, [best]):
            got = search(nd, peers, lt, gt, full)
            if got is not None:
                return got
    return None


def solve_one(nums, pos):
    n = nums[pos]
    k = nums[pos + 1]
    pos += 2
    size = n * n
    full = (1 << n) - 1
    dom = [full] * size
    for i in range(size):
        v = nums[pos + i]
        if v:
            dom[i] = 1 << (v - 1)
    pos += size
    lt = [[] for _ in range(size)]
    gt = [[] for _ in range(size)]
    for _ in range(k):
        r1, c1, r2, c2 = nums[pos:pos + 4]
        pos += 4
        a = r1 * n + c1
        b = r2 * n + c2
        lt[a].append(b)
        gt[b].append(a)
    peers = []
    for r in range(n):
        for c in range(n):
            ps = [r * n + x for x in range(n) if x != c]
            ps += [x * n + c for x in range(n) if x != r]
            peers.append(ps)
    if not propagate(dom, peers, lt, gt, full, list(range(size))):
        return pos, ""
    solved = search(dom, peers, lt, gt, full)
    lines = []
    for r in range(n):
        row = solved[r * n:(r + 1) * n]
        lines.append(" ".join(str(d.bit_length()) for d in row))
    return pos, "\n".join(lines)


def main():
    data = None
    out_path = None
    try:
        if not sys.stdin.isatty():
            data = sys.stdin.buffer.read()
    except (ValueError, OSError):
        data = None
    if not data:
        data = None
        in_dir = "/input"
        if os.path.isdir(in_dir):
            names = [x for x in os.listdir(in_dir) if x.endswith(".in")]
            if names:
                name = sorted(names)[0]
                with open(os.path.join(in_dir, name), "rb") as fh:
                    data = fh.read()
                out_path = os.path.join("/output", name[:-3] + ".out")
    if data is None:
        return
    nums = list(map(int, data.split()))
    if not nums:
        return
    t = nums[0]
    pos = 1
    parts = []
    for _ in range(t):
        pos, text = solve_one(nums, pos)
        parts.append(text)
    result = "\n".join(parts) + "\n"
    if out_path:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w") as fh:
            fh.write(result)
    else:
        sys.stdout.write(result)


if __name__ == "__main__":
    main()
