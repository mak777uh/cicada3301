"""Tier 1's actual step rule, read off the ciphertext now that plaintext and key are both in hand.

K-INST-279 established that the strict filter does not generate tier 1, so the question stops being "which decoder reads it" and
becomes "what did the maker actually do".  With the plaintext, the ciphertext and the key all known, every printed position
answers that directly: the phase is where (c - p) mod 29 sits in the key cycle, and the step between positions is the
difference of the phases.  A step of one is ordinary use; a step of two means a key symbol was spent and discarded, and the
condition under which that happens is testable - the discarded output either repeated the previous cipher rune or it did not.
The strict rule predicts that it always did.  Counting how often it did not, and how often a doublet was printed instead, gives
the maker's filter probability as a number rather than a guess, and that number is what tiers 2 and 3 and the real book need.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402

N = 29
C20 = os.path.join(HERE, "c20")


def main():
    spec = json.load(open(os.path.join(C20, "tier1_spec.json")))
    K = spec["key"]
    decoys = set(spec["decoys"])
    P = gp.runes_to_indices(open(os.path.join(C20, "tier1_read_full.txt"), encoding="utf-8").read())
    C = gp.runes_to_indices(open(os.path.join(C20, "tier1.txt"), encoding="utf-8").read())
    print("plaintext %d, printed %d, key %s, %d spliced interrupters" % (len(P), len(C), K, len(decoys)))

    # walk: splices consume a printed rune but no key symbol and no plaintext rune
    t, j = 0, None
    steps = {"1": 0, "2": 0, "other": 0}
    redrawn_strict = 0        # spent symbol whose discarded output did repeat the previous cipher rune
    redrawn_free = 0          # spent symbol whose discarded output did not
    doublets_printed = 0      # the would-be doublet was printed
    would_be = 0              # positions where the raw sum equals the previous cipher rune
    mismatched = 0
    prev_cipher = None
    detail = []
    for i, c in enumerate(C):
        if i in decoys:
            continue
        x = (c - P[t]) % N
        if x not in K:
            mismatched += 1
            continue
        r = K.index(x)
        if j is None:
            j = r
            steps_start = r
        else:
            step = (r - j) % len(K)
            if step == 0:
                step = len(K)                          # a full cycle: eight key symbols spent
            steps[str(step) if step in (1, 2) else "other"] += 1
            if prev_cipher is not None and step > 1:
                discarded = (P[t] + K[j % len(K)]) % N
                if discarded == prev_cipher:
                    redrawn_strict += 1
                else:
                    redrawn_free += 1
                detail.append((i, step, discarded == prev_cipher))
            j = j + step
        # would a plain use have produced a doublet here?
        if prev_cipher is not None:
            plain_out = (P[t] + K[j % len(K)]) % N
            if plain_out == prev_cipher:
                would_be += 1
                if c == prev_cipher:
                    doublets_printed += 1
        prev_cipher = c
        t += 1
    print("plaintext runes consumed: %d of %d" % (t, len(P)))
    print("unmatched positions (value not in the key cycle): %d" % mismatched)
    print("steps of one: %d, of two: %d, other: %d" % (steps["1"], steps["2"], steps["other"]))
    print("spent symbols whose discarded output repeated the previous cipher rune (strict): %d" % redrawn_strict)
    print("spent symbols that did not (the rule is not strict): %d" % redrawn_free)
    print("positions where a plain use would have printed a doublet: %d" % would_be)
    print("  of those, doublets actually printed: %d" % doublets_printed)
    if would_be:
        print("  implied filter probability: %.3f  (the rig's fitted coin is 0.813)"
              % (1.0 - doublets_printed / would_be))
    out = {"steps": steps, "strict_redraws": redrawn_strict, "free_redraws": redrawn_free,
           "would_be_doublets": would_be, "doublets_printed": doublets_printed,
           "filter_probability": (1.0 - doublets_printed / would_be) if would_be else None,
           "start_phase": steps_start, "key_symbols_used": j}
    json.dump(out, open(os.path.join(HERE, "lane_707_step_rule.json"), "w"), indent=1)
    print("\nwrote lane_707_step_rule.json")


if __name__ == "__main__":
    main()
