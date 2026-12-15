import os
import sys
from math import gcd, isqrt

SMALL = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41,
    43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
)

_PM1 = None


def is_prime(n):
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    if n < 4759123141:
        bases = (2, 7, 61)
    elif n < 1152302898747:
        bases = (2, 3, 5, 7, 11)
    elif n < 3474749660383:
        bases = (2, 3, 5, 7, 11, 13)
    else:
        bases = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)
    for a in bases:
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def rho_gen(n):
    c = 1
    paused = False
    while True:
        y = 2
        g = 1
        r = 1
        q = 1
        x = y
        ys = y
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = 128 if r - k > 128 else r - k
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += 128
            if g == 1 and r == 1024 and not paused:
                paused = True
                yield None
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
            if g == n:
                c += 2
                paused = True
                continue
        yield g
        return


def build_pm1():
    half = 10000
    bs = bytearray(b"\x01") * (half + 1)
    bs[0] = 0
    i = 3
    while i * i <= 20000:
        if bs[i // 2]:
            start = i * i // 2
            bs[start::i] = b"\x00" * (((half - start) // i) + 1)
        i += 2
    exp = 65536
    idx = bs.find(1, 1)
    while idx <= 500:
        p = idx + idx + 1
        q = p
        while q * p <= 100000:
            q *= p
        exp *= q
        idx = bs.find(1, idx + 1)
    gaps = bytearray()
    prev = 504
    idx = bs.find(1, 505)
    while idx != -1:
        gaps.append(idx - prev)
        prev = idx
        idx = bs.find(1, idx + 1)
    return exp, bytes(gaps)


def pollard_p_minus_1(n):
    global _PM1
    if _PM1 is None:
        _PM1 = build_pm1()
    exp, gaps = _PM1
    a = pow(2, exp, n)
    g = gcd(a - 1, n)
    if g > 1:
        return g if g < n else None
    cur = pow(a, 1009, n)
    prod = cur - 1
    cache = [None] * 128
    cnt = 1
    batch_start = cur
    batch_i = -1
    for i, half in enumerate(gaps):
        gp = cache[half]
        if gp is None:
            gp = pow(a, half + half, n)
            cache[half] = gp
        cur = cur * gp % n
        prod = prod * (cur - 1) % n
        cnt += 1
        if cnt == 256:
            g = gcd(prod, n)
            if g > 1:
                if g < n:
                    return g
                c = batch_start
                gg = gcd(c - 1, n)
                if 1 < gg < n:
                    return gg
                for j in range(batch_i + 1, i + 1):
                    c = c * cache[gaps[j]] % n
                    gg = gcd(c - 1, n)
                    if 1 < gg < n:
                        return gg
                return None
            prod = 1
            cnt = 0
            batch_start = cur
            batch_i = i
    g = gcd(prod, n)
    return g if 1 < g < n else None


def split_factor(n):
    gen = rho_gen(n)
    g = next(gen)
    if g is None:
        g = pollard_p_minus_1(n)
        if g is not None:
            return g
        g = next(gen)
    return g


_FACTOR_CACHE = {}


def factor_rest(n, out):
    # The 128 inputs can share large prime factors, and rho splits often
    # revisit the same cofactor. Memoising each fully factored subproblem
    # turns those repeats into a tuple copy instead of a fresh rho run.
    cached = _FACTOR_CACHE.get(n)
    if cached is not None:
        out.extend(cached)
        return
    local = []
    root = isqrt(n)
    if root * root == n:
        factor_rest(root, local)
        factor_rest(root, local)
    elif is_prime(n):
        local.append(n)
    else:
        g = split_factor(n)
        factor_rest(g, local)
        factor_rest(n // g, local)
    local.sort()
    _FACTOR_CACHE[n] = tuple(local)
    out.extend(local)


def factor_line(x):
    out = []
    n = x
    for p in SMALL:
        if p * p > n:
            break
        while n % p == 0:
            out.append(p)
            n //= p
        if n == 1:
            break
    if n > 1:
        if n < 10201:
            out.append(n)
        else:
            factor_rest(n, out)
    out.sort()
    return " ".join(map(str, out))


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    inputs = [name for name in names if name.endswith(".in")]
    if inputs:
        name = sorted(inputs)[0]
        with open(os.path.join(in_dir, name), "rb") as handle:
            data = handle.read()
    else:
        name = None
        data = sys.stdin.buffer.read()
    nums = list(map(int, data.split()))
    if not nums:
        return
    count = nums[0]
    cache = {}
    lines = []
    for x in nums[1:1 + count]:
        line = cache.get(x)
        if line is None:
            line = factor_line(x)
            cache[x] = line
        lines.append(line)
    text = "\n".join(lines) + "\n" if lines else ""
    if name is not None:
        out_name = name[:-3] + ".out"
        with open(os.path.join(out_dir, out_name), "w") as handle:
            handle.write(text)
    else:
        sys.stdout.write(text)


if __name__ == "__main__":
    main()
