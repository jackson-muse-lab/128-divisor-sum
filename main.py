#!/usr/bin/env python3
"""Sum of divisors for up to 128 integers below 2^62.

Approach: strip small prime factors, test primality with a deterministic
Miller-Rabin test valid for all numbers below 2^64, split remaining
composites with Pollard's rho (Brent's cycle detection), then apply the
multiplicative formula for sigma.
"""

import os
import sys
from math import gcd
from random import Random

# Deterministic Miller-Rabin bases for n < 2^64.
_MR_BASES = (2, 325, 9375, 28178, 450775, 9780504, 1795265022)

_SMALL_PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61,
    67, 71, 73, 79, 83, 89, 97,
)

def is_prime(n: int) -> bool:
    if n < 2:
        return False
    for p in _SMALL_PRIMES:
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in _MR_BASES:
        a %= n
        if a == 0:
            continue
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = (x * x) % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _pollard_brent(n: int) -> int:
    """Return a non-trivial factor of composite n.

    Brent's variant of Pollard's rho: a checkpoint is held while the
    sequence advances in doubling windows, differences against the
    checkpoint are accumulated into a product, and one gcd per block of
    steps replaces a gcd per step.  Parameters are seeded from n so runs
    are reproducible; unlucky parameters are retried with the next seed.
    (Benchmarked against single-evaluation and product-list variants on
    31-bit-factor semiprimes; this form was the fastest.)
    """
    if n % 2 == 0:
        return 2
    if n % 3 == 0:
        return 3
    block = 256
    attempt = 0
    while True:
        rng = Random(n ^ (0x9E3779B97F4A7C15 + attempt))
        attempt += 1
        y = rng.randrange(1, n)
        c = rng.randrange(1, n)
        g = r = q = 1
        x = ys = 0
        while g == 1:
            x = y
            for _ in range(r):
                y = (y * y + c) % n
            k = 0
            while k < r and g == 1:
                ys = y
                step = block if r - k > block else r - k
                for _ in range(step):
                    y = (y * y + c) % n
                    q = q * (x - y) % n
                g = gcd(q, n)
                k += step
            r <<= 1
        if g == n:
            # The block contained collisions for both factors; replay it
            # one step at a time to isolate a single factor.
            g = 1
            while g == 1:
                ys = (ys * ys + c) % n
                g = gcd(x - ys, n)
        if g != n:
            return g
        # unlucky parameters; retry with fresh ones


def _factor_into(n: int, out: dict) -> None:
    stack = [n]
    while stack:
        cur = stack.pop()
        if cur == 1:
            continue
        if is_prime(cur):
            out[cur] = out.get(cur, 0) + 1
            continue
        d = _pollard_brent(cur)
        stack.append(d)
        stack.append(cur // d)


def sigma(n: int) -> int:
    """Sum of all positive divisors of n (n >= 1)."""
    if n == 1:
        return 1
    factors = {}
    rest = n
    for p in _SMALL_PRIMES:
        if p * p > rest:
            break
        while rest % p == 0:
            factors[p] = factors.get(p, 0) + 1
            rest //= p
    if rest > 1:
        _factor_into(rest, factors)
    result = 1
    for p, e in factors.items():
        result *= (pow(p, e + 1) - 1) // (p - 1)
    return result


def solve_text(text: str) -> str:
    data = list(map(int, text.split()))
    if not data:
        return ""
    count = data[0]
    values = data[1:1 + count]
    unique = list(dict.fromkeys(values))
    cache = {}
    # Hard 62-bit semiprimes dominate the runtime and are independent, so
    # spread a large batch over worker processes when possible.  Any
    # multiprocessing failure (restricted sandbox, single core) falls
    # back to the plain serial path.
    workers = min(os.cpu_count() or 1, 8)
    if len(unique) >= 16 and workers > 1:
        try:
            import multiprocessing

            ctx = multiprocessing.get_context("fork")
            with ctx.Pool(workers) as pool:
                answers = pool.map(sigma, unique, chunksize=1)
            cache = dict(zip(unique, answers))
        except Exception:
            cache = {}
    if not cache:
        cache = {value: sigma(value) for value in unique}
    lines = [str(cache[value]) for value in values]
    return "\n".join(lines) + ("\n" if lines else "")


def _grader_dirs():
    """Return (input_dir, output_dir) in grader mode, else None."""
    env_in = os.environ.get("MAKEFUN_INPUT_DIR")
    env_out = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if env_in or env_out:
        return env_in or "/input", env_out or "/output"
    if os.path.isdir("/input"):
        try:
            if any(name.endswith(".in") for name in os.listdir("/input")):
                return "/input", "/output"
        except OSError:
            pass
    return None


def main() -> None:
    dirs = _grader_dirs()
    if dirs is None:
        sys.stdout.write(solve_text(sys.stdin.read()))
        return
    input_dir, output_dir = dirs
    os.makedirs(output_dir, exist_ok=True)
    for name in sorted(os.listdir(input_dir)):
        if not name.endswith(".in"):
            continue
        with open(os.path.join(input_dir, name), "r", encoding="utf-8") as fh:
            answer = solve_text(fh.read())
        out_name = name[:-3] + ".out"
        with open(os.path.join(output_dir, out_name), "w", encoding="utf-8") as fh:
            fh.write(answer)


if __name__ == "__main__":
    main()
