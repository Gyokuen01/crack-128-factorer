# Crack 128 Big Numbers: Fastest Python Factorer

[![make.fun](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb.svg)](https://make.fun/c/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![rank](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Gyokuen01/crack-128-factorer/rank.svg)](https://make.fun/c/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)
[![reward](https://make.fun/badge/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb/Gyokuen01/crack-128-factorer/reward.svg)](https://make.fun/c/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb)

Entry for the make.fun bounty
[Crack 128 Big Numbers: Fastest Python Factorer](https://make.fun/c/u-bryanphan-crack-128-big-numbers-fastest-python-7c7273eb):
factor up to 128 integers below 2^62 into sorted prime factors, as fast as
possible in pure Python.

## Approach

- Trial division by the primes up to 97 strips small factors first.
- A perfect-square check handles prime squares instantly.
- Deterministic Miller-Rabin with size-dependent base sets (the seven
  Sinclair bases above 3.47e12, proven for all numbers below 2^64)
  decides primality.
- Composite leftovers are split by Pollard's rho with Brent cycle search
  and batched gcd. After the r = 1024 phase the rho pauses once for a
  Pollard p-1 attempt (stage 1 prime powers to 100000 for primes up to
  1000 via one C-level `pow`, then stage 2 over the primes to 20000 with
  batched gcd), which cracks a good share of hard semiprimes far faster
  than rho alone; if it misses, rho resumes where it left off.
- Duplicate inputs are answered from a cache, and the whole run is
  deterministic.

## Run

The grader runs `python3 -P -s main.py`; the program reads the single
`.in` file from `MAKEFUN_INPUT_DIR` (default `/input`) and writes the
matching `.out` file to `MAKEFUN_OUTPUT_DIR` (default `/output`). With
no input file present it reads the same format from stdin and prints to
stdout, e.g. the brief's sample:

```
$ printf '3\n360\n999999937\n1000000016000000063\n' | python3 -P -s main.py
2 2 2 3 3 5
999999937
1000000007 1000000009
```
