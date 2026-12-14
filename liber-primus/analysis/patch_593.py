"""Patch lane 593 so spliced interrupters are tracked by position, not removed by value."""
p = "/mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus/analysis/lane_593_filtered_plant.py"
s = open(p).read()

old_fn = '''def encipher(pt, L, seed, p_retry, p_f=0.0):
    rs = np.random.default_rng(seed)
    key = rs.integers(0, N, size=L)
    ct, prev, j, full = [], None, 0, []
    for p in pt:
        c = int((p + key[j % L]) % N)
        if prev is not None and c == prev and p_retry > 0 and rs.random() < p_retry:
            j += 1
            c = int((p + key[j % L]) % N)
        ct.append(c)
        prev = c
        full.append(c)
        if p_f and rs.random() < p_f:
            full.append(F)
        j += 1
    return np.asarray(ct, dtype=np.int64), np.asarray(full, dtype=np.int64), key'''

new_fn = '''def encipher(pt, L, seed, p_retry, p_f=0.0):
    """the book's mechanism, with the spliced interrupters tracked by position rather than by value

    A ciphertext rune can itself be index 0 - (p + k) reach it whenever p + k does - so stripping every zero from the
    printed stream deletes real ciphertext and desynchronises the plant by one rune per deletion.  The first version of
    this lane did exactly that and reported 0.15 recovery on plants that decode.
    """
    rs = np.random.default_rng(seed)
    key = rs.integers(0, N, size=L)
    ct, prev, j, full, spliced = [], None, 0, [], []
    for p in pt:
        c = int((p + key[j % L]) % N)
        if prev is not None and c == prev and p_retry > 0 and rs.random() < p_retry:
            j += 1
            c = int((p + key[j % L]) % N)
        ct.append(c)
        prev = c
        full.append(c)
        if p_f and rs.random() < p_f:
            spliced.append(len(full))
            full.append(F)
        j += 1
    return (np.asarray(ct, dtype=np.int64), np.asarray(full, dtype=np.int64),
            np.asarray(spliced, dtype=np.int64), key)'''

assert old_fn in s
s = s.replace(old_fn, new_fn)

old_use = '''                        core, full, k = encipher(pt, L, seed=5930 + n + L + s, p_retry=p_retry, p_f=p_f)
                        ct = full[full != F]'''
new_use = '''                        core, full, spliced, k = encipher(pt, L, seed=5930 + n + L + s, p_retry=p_retry, p_f=p_f)
                        ct = np.delete(full, spliced) if len(spliced) else full'''
assert old_use in s
s = s.replace(old_use, new_use)
open(p, "w").write(s)
print("patched")
