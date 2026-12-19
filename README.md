# 128 Divisor Sum

[![make.fun · u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063) [![rank](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/jackson-muse-lab/128-divisor-sum/rank.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063) [![reward](https://make.fun/badge/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063/jackson-muse-lab/128-divisor-sum/reward.svg)](https://make.fun/bounty/u-anhtan7d123-128-big-numbers-divisor-sum-fastest-2c5e1063)

For each of up to 128 integers `X` (with `2 <= X <= 2^62 - 1`), compute the
sum of all positive divisors of `X`, including `1` and `X` itself.

## Approach

Trial division up to `2^31` is far too slow for hard 62-bit semiprimes, so
each number is factored instead and the multiplicative formula for the
divisor-sum function is applied to the prime factorization:

```
sigma(prod p_i^e_i) = prod (p_i^(e_i+1) - 1) / (p_i - 1)
```

Factorization pipeline:

1. **Strip small factors** — trial-divide by the primes up to 97.
2. **Deterministic Miller-Rabin** — the base set
   `{2, 325, 9375, 28178, 450775, 9780504, 1795265022}` is exact for every
   integer below `2^64`, so large primes are recognized immediately.
3. **Pollard's rho, Brent variant** — remaining composites are split with
   Brent's cycle detection, accumulating checkpoint differences into a
   product so only one `gcd` is needed per block of 256 steps. Parameters
   are seeded from the number being factored, making runs reproducible.
4. **Caching and parallelism** — duplicate inputs are answered from a
   cache, and batches of 16 or more distinct values are spread over worker
   processes when available (with an automatic serial fallback).

Only the Python standard library is used.

## Input / output

Input:

```
N
X1
X2
...
XN
```

- Line 1: integer `N` with `1 <= N <= 128`.
- Next `N` lines: one integer `X` per line, `2 <= X <= 4611686018427387903`.

Output: `N` lines, line `i` containing the sum of all positive divisors
of `Xi`.

Example:

Input:

```
3
6
28
36
```

Output:

```
12
56
91
```

## Running

Local mode (stdin/stdout):

```sh
python3 main.py < input.txt
echo "3
6
28
36" | python3 main.py
```

Grader mode: if an `/input` directory containing `.in` files exists, each
`/input/<id>.in` is read and its answers are written to `/output/<id>.out`
(the output directory is created if needed). The directories can be
overridden with the `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR`
environment variables:

```sh
MAKEFUN_INPUT_DIR=/path/to/in MAKEFUN_OUTPUT_DIR=/path/to/out python3 main.py
```
