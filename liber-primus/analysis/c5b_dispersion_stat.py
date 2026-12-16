"""C5b statistic: does the doublet site count disperse across fixed blocks more than a constant rate allows?

The anomaly the challenge hides is a *rate that changes*, with both classes matched on T7 and on the doublet count. So the statistic that should see it is
not another gap autocorrelation - it is the dispersion of the site counts across blocks of the stream, which a constant rate fixes at the multinomial
value and a step-changed rate inflates.

Site = a position i where x[i] == x[i-1]. With n sites in B equal blocks and expected n/B each, the Pearson statistic sum (o - e)^2 / e has mean B-1
under a constant rate; a session mechanism adds variance on top. The statistic returned is that Pearson value divided by (B-1), so 1.0 is the constant-rate
value and larger means more mechanism-like.
"""
import numpy as np

NAME = "block dispersion of doublet sites, Pearson over (B-1)"
DIRECTION = +1
B = 48


def statistic(x, page=None):
    a = np.asarray(x, dtype=np.int64)
    sites = np.flatnonzero(a[1:] == a[:-1]) + 1
    n = len(sites)
    if n < 8:
        return 0.0
    edges = np.linspace(0, len(a), B + 1).astype(int)
    counts = np.diff(np.searchsorted(edges, sites, side="right")) if False else np.array(
        [np.count_nonzero((sites >= edges[b]) & (sites < edges[b + 1])) for b in range(B)], dtype=np.float64)
    e = n / B
    return float(((counts - e) ** 2 / e).sum() / (B - 1))
