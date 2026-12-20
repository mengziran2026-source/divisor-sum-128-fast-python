import os
from math import gcd, isqrt


def sieve(n):
    s = bytearray([1]) * n
    s[0:2] = b"\0\0"
    for i in range(2, isqrt(n - 1) + 1):
        if s[i]:
            s[i * i :: i] = bytearray(len(range(i * i, n, i)))
    return [i for i in range(n) if s[i]]


S = sieve(1000)
T = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37)
# Seven bases deciding every n < 2**64; small-prime bases miss pseudoprimes.
B = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def prime(n):
    for p in T:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while not d & 1:
        d >>= 1
        s += 1
    for a in B:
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
    """Pollard rho, Brent's cycle search; 0 means this constant failed."""
    g = r = q = 1
    while g == 1:
        if r > (1 << 18):
            return 0
        x = y
        for _ in range(r):
            y = (y * y + c) % n
        k = 0
        while k < r and g == 1:
            ys = y
            for _ in range(min(128, r - k)):
                y = (y * y + c) % n
                q = q * abs(x - y) % n
            g = gcd(q, n)
            k += 128
        r <<= 1
    if g == n:
        g = 1
        for _ in range(1 << 16):
            ys = (ys * ys + c) % n
            g = gcd(abs(x - ys), n)
            if g != 1:
                break
        if g == 1 or g == n:
            return 0
    return g


def rho(n):
    # Deterministic restarts: another constant or start fixes the cases where
    # x^2 + 1 from 2 ends without a factor. No randomness, so runs agree.
    for c in (1, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43,
              47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103,
              107, 109, 113):
        f = brent(n, c, 2 + c % 7)
        if 1 < f < n:
            return f
    for c in (1, 3, 5, 7, 11, 13, 17, 19):
        x = y = 2 + c % 7
        for _ in range(1 << 17):
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            g = gcd(abs(x - y), n)
            if g == n:
                break
            if g > 1:
                return g
    for d in range(3, min(isqrt(n), 1 << 20) + 1, 2):
        if n % d == 0:
            return d
    return n


def fac(n, o, m=1):
    if n == 1:
        return
    if prime(n):
        o[n] = o.get(n, 0) + m
        return
    r = isqrt(n)
    if r * r == n:
        fac(r, o, m * 2)
        return
    f = rho(n)
    if 1 < f < n:
        fac(f, o, m)
        fac(n // f, o, m)
    else:
        o[n] = o.get(n, 0) + m


def sigma(n):
    r = 1
    for p in S:
        if n % p == 0:
            e = 0
            while n % p == 0:
                n //= p
                e += 1
            r *= (p ** (e + 1) - 1) // (p - 1)
    if n > 1:
        if prime(n):
            r *= n + 1
        else:
            o = {}
            fac(n, o)
            for p, e in o.items():
                r *= (p ** (e + 1) - 1) // (p - 1)
    return r


def main():
    i = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    o = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    f = next(x for x in os.listdir(i) if x.endswith(".in"))
    d = open(os.path.join(i, f), "rb").read().split()
    c = {}
    a = []
    for x in d[1:]:
        n = int(x)
        if n not in c:
            c[n] = sigma(n)
        a.append(str(c[n]))
    open(os.path.join(o, f[:-3] + ".out"), "w").write("\n".join(a) + "\n")


main()
