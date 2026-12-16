"""C18 discovery attempt: is there an echo at lag 5 in the rune stream?

The admitted law (Round 48 / M1) makes the rune stream a random walk on Z_29 with independent increments, so
x[i] == x[i+k] at rate 1/29 for every k >= 1 - a constant, flat equality profile across lags. This corpus has
an excess at lag 5 that we measured in our own lane (z = +3.07 on the corpus as pinned here) and that
RiskAverseTech/cicada-ioc reports independently. Luxia's 28-direction battery tested lag 2 (s04) and lag 3 (s06)
equality counts and found nothing there, so lag 5 is an uncovered direction and it is a *positive* claim about
the book, not a negative one.

Statistic: the count of positions where x[i] == x[i-5]. Plant: the same admitted law with an echo injected at
lag 5 at 1 per cent of positions, which is the deviation the statistic claims to see.
"""
import numpy as np

NAME = "lag-5 rune equality count"
CLAIM = "an echo at lag 5: x[i] == x[i-5] more often than independent increments allow"
DIRECTION = +1
P0 = 86 / 12955
N = 29


def statistic(x, page):
    a = np.asarray(x, dtype=np.int64)
    if len(a) < 6:
        return 0.0
    return float(np.sum(a[5:] == a[:-5]))


def plant(seed, page):
    n = len(page)
    rng = np.random.default_rng([int(seed), 55])
    u = rng.integers(1, N, n)
    u[rng.random(n) < P0] = 0
    u[0] = rng.integers(0, N)
    x = np.cumsum(u) % N
    for k in np.flatnonzero(rng.random(n) < 0.01):
        if k >= 5:
            x[k] = x[k - 5]
    return [int(v) for v in x]
