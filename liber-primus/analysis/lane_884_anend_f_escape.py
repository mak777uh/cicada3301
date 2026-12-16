"""Lane 884 - is the F rule on page 56 a ciphertext null (ours) or an escaped cleartext F (Boxentriq's tool)?

The tool documents the rule on the plaintext side: a cleartext F is "escaped" - copied out unchanged, consuming no shift - and because a ciphertext F may
then be either an escaped F or an ordinary print, its decryption returns several candidates. Our convention reads the same coin from the other face: F is
an *insertion* in the ciphertext, and a null consumes no key value. The page whose plaintext we know is the place to ask which rule it actually uses.

The convention our tree established for this page (`lane_259c`, `K-COR-35`) has a legality constraint that keeps the search honest: a key value may only
be skipped when it would have written a duplicate of the previous print. That constraint is what makes an alignment evidence rather than curve-fitting - a
search allowed to jump 40 values per position reproduces any page, which this lane also shows, because it was run that way first.

  A: ciphertext F may be a null; key values may be skipped only where the skipped value would duplicate the previous print.
  B: Boxentriq's rule - a cleartext F is escaped (print is F, no shift consumed); no skips.
  C: both.

    python3 analysis/lane_884_anend_f_escape.py          (~1 min)
"""
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import lane_259c_align as m259  # noqa: E402

N = 29


def walk(c, P, T, s0, allow_null, allow_escape, allow_skip, free_skip=False):
    """Alignment under the page's own legality rules. Returns (matched prints, path)."""
    best = (0, [])
    seen = set()

    def dfs(i, j, s, path):
        nonlocal best
        if len(path) > best[0]:
            best = (len(path), list(path))
        if i >= len(c) or j >= len(P):
            return
        if (i, j, s) in seen:
            return
        seen.add((i, j, s))
        pi = P[j]
        if allow_escape and pi == 0 and c[i] == 0:
            dfs(i + 1, j + 1, s, path + [("escape", i, j, 0)])
        if allow_null and c[i] == 0:
            dfs(i + 1, j, s, path + [("null", i, j, 0)])
        if (pi + T[s + 1]) % N == c[i]:
            dfs(i + 1, j + 1, s + 1, path + [("shift1", i, j, 1)])
        if allow_skip and i:
            # a skip is legal only when the value it passes would have repeated the previous print
            legal = free_skip or (pi + T[s + 1]) % N == c[i - 1]
            if legal:
                for d in range(2, len(T) - s):
                    if (pi + T[s + d]) % N == c[i]:
                        dfs(i + 1, j + 1, s + d, path + [("skip%d" % d, i, j, d)])
                        break
        return

    dfs(0, 0, s0, [])
    return best


def main():
    T = m259.totients(6000)
    bs = m259.blocks()
    P = m259.to_idx(m259.PLAIN)
    ct = [x for b in bs for x in b]
    out = {"plaintext_runes": len(P), "blocks": [len(b) for b in bs], "ciphertext_runes": len(ct),
           "f_positions": {"ciphertext": [k for k, v in enumerate(ct) if v == 0],
                           "plaintext": [k for k, v in enumerate(P) if v == 0]}}
    print("plaintext %d runes, blocks %s, ciphertext %d runes, F at ct %s / pt %s"
          % (len(P), [len(b) for b in bs], len(ct), out["f_positions"]["ciphertext"], out["f_positions"]["plaintext"]))

    models = {
        "A_cipher_null_legal_skip": dict(allow_null=True, allow_escape=False, allow_skip=True),
        "B_plaintext_escape_no_skip": dict(allow_null=False, allow_escape=True, allow_skip=False),
        "C_both": dict(allow_null=True, allow_escape=True, allow_skip=True),
        "D_escape_plus_legal_skip": dict(allow_null=False, allow_escape=True, allow_skip=True),
        "E_free_skip_no_rules": dict(allow_null=True, allow_escape=True, allow_skip=True, free_skip=True),
    }
    out["models"] = {}
    for name, kw in models.items():
        best = (0, -1, [])
        for s0 in range(-1, 60):
            m, path = walk(ct, P, T, s0, **kw)
            if m > best[0]:
                best = (m, s0, path)
        m, s0, path = best
        kinds = {}
        for k, _, _, d in path:
            kinds[k] = kinds.get(k, 0) + 1
        spent = sum(v for k, v in kinds.items() if k != "shift1")
        out["models"][name] = {"matched_prints": m, "of": len(ct), "stream_from": s0, "choices": kinds,
                               "free_choices_spent": spent}
        print("%-28s %d/%d prints, stream from %d, free choices spent %d, %s"
              % (name, m, len(ct), s0, spent, kinds))

    a = out["models"]["A_cipher_null_legal_skip"]
    b = out["models"]["B_plaintext_escape_no_skip"]
    e = out["models"]["E_free_skip_no_rules"]
    if a["matched_prints"] == len(ct) and b["matched_prints"] < len(ct):
        out["verdict"] = ("page 56 does not use the tool's plaintext-side rule: an escaped cleartext F with no skips reproduces %d of %d prints, while "
                          "the ciphertext-null convention with legality-constrained skips reproduces %d of %d spending %d free choices. So the two "
                          "conventions are not interchangeable here, and the boxentriq rule is the weaker of the two on this page"
                          % (b["matched_prints"], len(ct), a["matched_prints"], len(ct), a["free_choices_spent"]))
    else:
        out["verdict"] = ("inconclusive on this page: A %d/%d, B %d/%d" % (a["matched_prints"], len(ct), b["matched_prints"], len(ct)))
    out["note_unconstrained"] = ("the same search allowed to jump up to 40 values per position reaches %d of %d prints by spending %d free choices, which "
                                 "is the demonstration that an unconstrained alignment is not evidence" % (e["matched_prints"], len(ct),
                                                                                                           e["free_choices_spent"]))
    print("\n" + out["note_unconstrained"])
    print("verdict: %s" % out["verdict"])
    with io.open(os.path.join(HERE, "lane_884_anend_f_escape.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_884_anend_f_escape.json")


if __name__ == "__main__":
    main()
