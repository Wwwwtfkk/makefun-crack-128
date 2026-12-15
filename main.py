import os
from math import gcd, isqrt

# primes below 1000 by a tiny sieve, and their product for one batched gcd
_lim = 1000
_sieve = bytearray(b"\x01") * _lim
_sieve[0:2] = b"\x00\x00"
for _i in range(2, 32):
    if _sieve[_i]:
        _sieve[_i * _i::_i] = b"\x00" * ((_lim - 1 - _i * _i) // _i + 1)
SMALL = [i for i in range(_lim) if _sieve[i]]
PRIMORIAL = 1
for _p in SMALL:
    PRIMORIAL *= _p
SMALL_SET = frozenset(SMALL)
BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)


def is_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = (d & -d).bit_length() - 1
    d >>= s
    for a in BASES:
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


def brent(n):
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    c = 1
    while True:
        y = 2
        r = 1
        q = 1
        g = 1
        m = 128
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                lim = m if m < r - k else r - k
                for _ in range(lim):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += m
            r <<= 1
        if g == n:
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        c += 1


def split(n, out):
    if n == 1:
        return
    if is_prime(n):
        out.append(n)
        return
    r = isqrt(n)
    if r * r == n:
        split(r, out)
        split(r, out)
        return
    d = brent(n)
    split(d, out)
    split(n // d, out)


def factor(n):
    out = []
    g = gcd(n, PRIMORIAL)
    if g > 1:
        for p in SMALL:
            if p * p > n:
                break
            while n % p == 0:
                out.append(p)
                n //= p
            if n == 1:
                break
    if n > 1:
        if n in SMALL_SET or is_prime(n):
            out.append(n)
        else:
            split(n, out)
    out.sort()
    return " ".join(map(str, out))


def main():
    name = os.listdir("/input")[0]
    with open("/input/" + name, "rb") as f:
        data = f.read().split()
    nums = [int(x) for x in data[1:]]
    cache = {}
    lines = []
    for n in nums:
        v = cache.get(n)
        if v is None:
            v = cache[n] = factor(n)
        lines.append(v)
    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open("/output/" + out_name, "w") as f:
        f.write("\n".join(lines) + "\n")


main()
