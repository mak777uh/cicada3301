"""Patch lane 592's plant so spliced interrupters are tracked by position, not removed by value."""
p = "/mnt/c/Users/Admin/.vibe/scratch/be5a1e5c-82de-4162-b54e-4323cdf2c74a/repo/liber-primus/analysis/lane_592_c20_tier1.py"
s = open(p).read()

old = '''    rs = np.random.default_rng(seed)
    key = rs.integers(0, N, size=L)
    ct, prev, j, full = [], None, 0, []
    for p in pt:
        c = int((p + key[j % L]) % N)
        if prev is not None and c == prev and rs.random() < p_retry:
            j += 1
            c = int((p + key[j % L]) % N)
        ct.append(c)
        prev = c
        full.append(c)
        if rs.random() < p_f:
            full.append(F)
        j += 1
    return pt, np.asarray(ct, dtype=np.int64), np.asarray(full, dtype=np.int64), key'''

new = '''    rs = np.random.default_rng(seed)
    key = rs.integers(0, N, size=L)
    ct, prev, j, full, spliced = [], None, 0, [], []
    for p in pt:
        c = int((p + key[j % L]) % N)
        if prev is not None and c == prev and rs.random() < p_retry:
            j += 1
            c = int((p + key[j % L]) % N)
        ct.append(c)
        prev = c
        full.append(c)
        if rs.random() < p_f:
            spliced.append(len(full))
            full.append(F)
        j += 1
    return (pt, np.asarray(ct, dtype=np.int64), np.asarray(full, dtype=np.int64),
            np.asarray(spliced, dtype=np.int64), key)'''

assert old in s, "plant body not found"
s = s.replace(old, new)

old_use = '''        pt, ct, full, key = plant(n_plant, L_true)
        core_p = full[full != F]'''
new_use = '''        pt, ct, full, spliced, key = plant(n_plant, L_true)
        core_p = np.delete(full, spliced) if len(spliced) else full'''
assert old_use in s, "plant call not found"
s = s.replace(old_use, new_use)

# recovery must search rotations of the climbed key: a periodic key is defined up to rotation (K-INST-233)
old_rec = '''        kb = np.asarray(cells_p["L%d" % L_true]["key"], dtype=np.int64)
        _v, phi, _k = decode_align(core_p, kb, qlog())
        rec = np.asarray([(int(c) - int(kb[int(p) % L_true])) % N for c, p in zip(core_p, phi)], dtype=np.int64)
        m = min(len(rec), len(pt))
        arms["L%d" % L_true] = dict(true_length=L_true, runes=int(len(core_p)),
                                    found_length=best_p["length"], found_per_window=best_p["per_window"],
                                    true_length_per_window=cells_p["L%d" % L_true]["per_window"],
                                    recovery_at_true_length=round(float(np.mean(rec[:m] == pt[:m])), 4),'''
new_rec = '''        kb = np.asarray(cells_p["L%d" % L_true]["key"], dtype=np.int64)
        _v, phi, _k = decode_align(core_p, kb, qlog())
        phi = np.asarray(phi, dtype=np.int64)
        m = min(len(core_p), len(pt))
        rec_best = 0.0
        for r in range(L_true):
            rec = (core_p[:m] - kb[(phi[:m] + r) % L_true]) % N
            rec_best = max(rec_best, float(np.mean(rec == pt[:m])))
        arms["L%d" % L_true] = dict(true_length=L_true, runes=int(len(core_p)),
                                    found_length=best_p["length"], found_per_window=best_p["per_window"],
                                    true_length_per_window=cells_p["L%d" % L_true]["per_window"],
                                    recovery_at_true_length=round(rec_best, 4),'''
assert old_rec in s, "recovery block not found"
s = s.replace(old_rec, new_rec)
open(p, "w").write(s)
print("patched")
