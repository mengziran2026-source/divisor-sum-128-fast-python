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
MR_BASES = (2, 3, 5, 7, 11, 13, 17)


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
    """Pollard rho, Brent's cycle search, a gcd every 128 steps."""
    m = 128
    g = r = q = 1
    while g == 1:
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
        while g == 1:
            ys = (ys * ys + c) % n
            g = gcd(abs(x - ys), n)
        if g == n:
            return None
    return g


def find_factor(n):
    f = brent(n, 1, 2)
    if f is not None:
        return f
    for d in range(3, isqrt(n) + 1, 2):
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
