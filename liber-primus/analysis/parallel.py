"""Fork across the machine's cores, the way this repository now requires.

PROTOCOL.md 1a: if a run projects longer than fifteen minutes, optimise before launching. The first lever is always this one - the
work here is scoring candidates against a read-only state, so the state belongs in the parent and the children inherit it
copy-on-write. Hand-rolled pools were the reason two sweeps in this repository were written single-process and took half an hour
each.

    from parallel import parallel_map
    build_the_trie()                      # anything the workers only read
    for word, score in parallel_map(score_one, words, procs=12):
        ...
"""
import multiprocessing as mp
import os


def _call(args):
    fn, item = args
    return fn(item)


def parallel_map(fn, items, procs=None, chunksize=50):
    """yield results in completion order; fn must be picklable and must not rely on state built inside the parent after fork"""
    items = list(items)
    if not items:
        return
    procs = procs or max(1, (os.cpu_count() or 2) - 4)
    if procs == 1 or len(items) == 1:
        for it in items:
            yield fn(it)
        return
    with mp.get_context("fork").Pool(procs) as pool:
        for res in pool.imap_unordered(_call, [(fn, it) for it in items], chunksize=chunksize):
            yield res


def throughput(label, n, seconds):
    """print the two numbers that decide whether a run is worth launching"""
    rate = n / max(1e-9, seconds)
    print("%s: %d items in %.0fs = %.0f/s" % (label, n, seconds, rate))
    return rate
