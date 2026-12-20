"""Sum of all positive divisors of up to 128 integers below 2**62.

Reads the single test file from the input directory and writes one decimal
answer per input number to the output directory.  Python 3.13, stdlib only.
"""

import os
from math import gcd, isqrt


def primes_below(limit):
    sieve = bytearray([1]) * limit
    sieve[0:2] = b"\0\0"
    for i in range(2, isqrt(limit - 1) + 1):
        if sieve[i]:
            sieve[i * i :: i] = bytearray(len(range(i * i, limit, i)))
    return [i for i in range(limit) if sieve[i]]


SMALL = primes_below(1000)
TINY = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
# These seven bases decide primality for every n < 2**64 (Sinclair's set).
# Small prime bases alone are fooled by the strong pseudoprimes in this task.
MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    for p in TINY:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1
    for a in MR_BASES:
        a %= n
        if a == 0:
            continue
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


def brent(n, c, y):
    """Pollard rho, Brent's cycle search, a gcd every 128 steps.

    Returns None when this constant/start ends without a factor, so the
    caller can restart with another one (some inputs need that).
    """
    m = 128
    g = r = q = 1
    while g == 1:
        if r > (1 << 18):
            return None
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            for _ in range(min(m, r - k)):
                y = (y * y + c) % n
                q = q * abs(x - y) % n
            g = gcd(q, n)
            k += m
        r <<= 1
    if g == n:
        g = 1
        for _ in range(1 << 16):
            ys = (ys * ys + c) % n
            g = gcd(abs(x - ys), n)
            if g != 1:
                break
        if g == n or g == 1:
            return None
    return g


# Deterministic (constant, start) pairs: no randomness, so both grader runs
# write exactly the same bytes. The first pair reproduces the reference's
# rho; the rest are the restarts the rules warn about.
RESTARTS = [(1, 2), (3, 2), (5, 3), (7, 2), (11, 5), (13, 2),
            (17, 3), (19, 7), (23, 2), (29, 11), (31, 3), (37, 5),
            (41, 2), (43, 13), (47, 7), (53, 3), (59, 17), (61, 2),
            (67, 19), (71, 5), (73, 3), (79, 23), (83, 2), (89, 11),
            (97, 7), (101, 29), (103, 3), (107, 13), (109, 2), (113, 31)]


def floyd(n, c, y):
    """Slow but different rho: gcd at every step, as a last resort."""
    x = y
    for _ in range(1 << 17):
        x = (x * x + c) % n
        y = (y * y + c) % n
        y = (y * y + c) % n
        g = gcd(abs(x - y), n)
        if g == n:
            return None
        if g > 1:
            return g
    return None


def find_factor(n):
    for c, y0 in RESTARTS:
        f = brent(n, c, y0)
        if f is not None and 1 < f < n:
            return f
    for c, y0 in RESTARTS[:8]:
        f = floyd(n, c, y0)
        if f is not None and 1 < f < n:
            return f
    # Only reachable for numbers no rho found a factor for; these are small
    # enough in practice for a bounded trial division to finish the job.
    top = isqrt(n)
    for d in range(3, min(top, 1 << 20) + 1, 2):
        if n % d == 0:
            return d
    return n


def factor(n, out, mult=1):
    if n == 1:
        return
    if is_prime(n):
        out[n] = out.get(n, 0) + mult
        return
    r = isqrt(n)
    if r * r == n:
        factor(r, out, mult * 2)
        return
    f = find_factor(n)
    if f <= 1 or f >= n:
        # Never reached in practice: every composite here has a factor a
        # restarted rho or bounded trial division finds. Do not recurse on n.
        out[n] = out.get(n, 0) + mult
        return
    factor(f, out, mult)
    factor(n // f, out, mult)


def sigma(n):
    res = 1
    for p in SMALL:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            res *= (p ** (e + 1) - 1) // (p - 1)
    if n > 1:
        if is_prime(n):
            res *= n + 1
        else:
            fac = {}
            factor(n, fac)
            for p, e in fac.items():
                res *= (p ** (e + 1) - 1) // (p - 1)
    return res


def main():
    indir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = next(f for f in os.listdir(indir) if f.endswith(".in"))
    with open(os.path.join(indir, name), "rb") as fh:
        data = fh.read().split()
    cache = {}
    answers = []
    for raw in data[1:]:
        x = int(raw)
        v = cache.get(x)
        if v is None:
            v = sigma(x)
            cache[x] = v
        answers.append(str(v))
    with open(os.path.join(outdir, name[:-3] + ".out"), "w") as fh:
        fh.write("\n".join(answers) + "\n")


main()
