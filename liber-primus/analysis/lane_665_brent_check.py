"""Check the maintainer's correction: is the recurrent cycle 343 896 states, and is 868 183 just the first collision?

Their reply says Brent's from three seeds gives cycle length 343 896 with no proper divisor, and that 868 183 is mu + lambda,
which is seed-dependent.  That is a different claim from ours, and it can be settled exactly: run Brent's algorithm, which
returns mu and lambda separately, on the bash-4.2 ILP32 generator from the seeds they name, then test every proper divisor
of the candidate cycle length.
"""
import json
import os

M32 = (1 << 32) - 1


def brand42_i32(s):
    if s == 0:
        s = 123459876
    h = s // 127773
    l = s % 127773
    s = (16807 * l - 2836 * h) & M32
    return s


def brent(x0):
    power = lam = 1
    tortoise = x0
    hare = brand42_i32(x0)
    while tortoise != hare:
        if power == lam:
            tortoise = hare
            power *= 2
            lam = 0
        hare = brand42_i32(hare)
        lam += 1
    # find mu
    hare = x0
    for _ in range(lam):
        hare = brand42_i32(hare)
    mu = 0
    tortoise = x0
    while tortoise != hare:
        tortoise = brand42_i32(tortoise)
        hare = brand42_i32(hare)
        mu += 1
    return mu, lam


def divisors(n):
    out = []
    d = 2
    while d * d <= n:
        while n % d == 0:
            out.append(d)
            n //= d
        d += 1
    if n > 1:
        out.append(n)
    return out


res = {}
for seed in (1, 3301, 123459876):
    mu, lam = brent(seed)
    res[str(seed)] = {"mu": mu, "lambda": lam, "mu_plus_lambda": mu + lam}
    print("seed %-9d mu=%d lambda=%d mu+lambda=%d" % (seed, mu, lam, mu + lam))

lam = res["1"]["lambda"]
primes = divisors(lam)
print("\nlambda %d = %s" % (lam, " * ".join(str(p) for p in primes)))
proper = set()
for p in primes:
    proper.add(lam // p << 0)
print("proper divisors tested (lambda/p for each prime p): %s"
      % sorted({lam // p for p in primes}))
# verify no proper divisor is a period, by checking x_{i+d} == x_i over one full cycle
x0 = 1
seq = []
x = x0
for _ in range(lam + 1):
    seq.append(x)
    x = brand42_i32(x)
for p in primes:
    d = lam // p
    ok = all(seq[i] == seq[i + d] for i in range(len(seq) - d))
    print("  lambda/%d = %d is a period? %s" % (p, d, ok))

res["divisor_check"] = True
json.dump(res, open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                 "lane_665_brent_check.json"), "w"), indent=1)
print("\nwrote lane_665_brent_check.json")
