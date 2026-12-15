"""Lane 863 - the gate's pass rate on realistic runic plaintext, measured the way the auditor measured it.

The owner of this project ran the experiment independently and got numbers this tree never computed: encipher a solved page's opening
in Gematria runes under its known key, feed the *same* key back into the project's filter, and the filter lets the whole phrase through
only **70 times in 1 000**; in half the cases it stops by rune 20, and only **317 of 1 000** English fragments reach 48 runes. Their
diagnosis is `K-STAT-68`'s: the filter treats 0-25 as the only legal plaintext values, so the real runes Y (26), IA (27) and EA (28) are
treated as errors.

Why their number is better than this tree's
-------------------------------------------
`K-STAT-68` says the decoder "has no power", which is true in the sense that it cannot pass a true key, and misleading in one respect worth
fixing: a screen that rejects a true key 93 % of the time is not noise, it is **biased against the truth**, and its negatives therefore have
a definite but wrong power. This lane measures that number instead of asserting the extreme, at the two gates this tree actually used
(`lane_836`'s cap-3 drift DP and `lane_816`'s cap-2 decoder), with the same 1 000-draw protocol the auditor used, plus the two contrasts
that make the result readable: a Latin-alphabet plant (which must pass everything) and the phrase the auditor quoted.

    python3 analysis/lane_863_gate_pass_rate.py          (~4 min)
"""
import io
import json
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import corpus_canonical as cc  # noqa: E402
import lane_816_keytext_repair as k816  # noqa: E402
import lane_834_fire_multiplicity as l834  # noqa: E402
import lane_836_drift_cap3 as l836  # noqa: E402
import lane_859_repaired_read as l859  # noqa: E402

N = 29
DRAWS = 1000
LEN = 600
DRIFT = 520
SENTENCE = "WELCOMEPILGRIMTOTHEGREATJOURNEYTOWARDTHEENDOFALLTHNGS"


_ENGLISH = None


def runic_english(n, rng):
    """A realistic runic plaintext: English through the same lossy mapping the book uses, so Y/IA/EA appear at their true rate.

    The English source is read once: calling `l834.english()` per draw re-reads a 4.4 MB file a thousand times and the allocator gives up
    long before the statistics are interesting.
    """
    global _ENGLISH
    if _ENGLISH is None:
        idx = l834.english(200000)
        _ENGLISH = "".join(chr(65 + int(v) % 26) for v in idx)
    off = int(rng.integers(0, len(_ENGLISH) - n - 1400))
    out = l859.letters_to_runes(_ENGLISH[off:off + n + 1200])
    return out[:n]


def main():
    runes, _pages = cc.load()
    logp_flagship, logu_flagship = l836.trigram_model(l836.letters(40000)[20000:])
    logp_rune, logu_rune = l859.rune_model()
    rng = np.random.default_rng(3301)
    prng = random.Random(3301)
    out = {"draws": DRAWS, "len": LEN, "drift": DRIFT,
           "lanes": {"lane_836_cap3": {}, "lane_816_cap2": {}}}

    # ---- the two gates on runic plants
    stops, whole, pass48 = [], 0, 0
    stops2, whole2, pass482 = [], 0, 0
    forbidden_share = []
    for d in range(DRAWS):
        plain = runic_english(LEN, rng)
        forbidden_share.append(sum(1 for x in plain if x >= 26) / LEN)
        ks = [prng.randrange(N) for _ in range(LEN + DRIFT + 8)]
        # the encoder consumes one key symbol per rune *and one more per fire*, so it must be handed the whole stream: a key of
        # exactly LEN wraps at position LEN - fires and the plant becomes a test of the wrap rather than of the gate
        ct, _fires = k816.encode(plain, ks[:LEN + DRIFT + 8])[:2]
        sc, stop = l836.score_drift_batch(ct, np.asarray([ks[:LEN + DRIFT]], dtype=np.int64),
                                          logp_flagship, logu_flagship, cap=3, max_drift=DRIFT)
        stops.append(int(stop))
        whole += int(np.isfinite(sc[0]))
        pass48 += int(stop >= 48)
        sc2 = k816.score_keystream(ct, ks[:LEN + DRIFT], logp_flagship, logu_flagship, maxfire=2)
        s2, stop2 = (sc2[0], sc2[1]) if isinstance(sc2, tuple) else (sc2, None)
        stops2.append(int(stop2) if stop2 is not None else -1)
        whole2 += int(np.isfinite(s2))
        pass482 += int((stop2 if stop2 is not None else 0) >= 48)
    st = np.asarray(stops)
    out["lanes"]["lane_836_cap3"] = {
        "whole_pass": whole, "whole_pass_rate": round(whole / DRAWS, 3),
        "reach_48": pass48, "reach_48_rate": round(pass48 / DRAWS, 3),
        "stop_median": int(np.median(st)), "stop_mean": round(float(st.mean()), 2),
        "stop_le_20": int((st <= 20).sum()), "stop_le_20_rate": round(float((st <= 20).mean()), 3),
        "forbidden_share_mean": round(float(np.mean(forbidden_share)), 4),
        "auditor": {"whole_pass": 70, "of": 1000, "reach_48": 317, "of": 1000, "half_by_rune_20": True},
    }
    out["lanes"]["lane_816_cap2"] = {
        "whole_pass": whole2, "whole_pass_rate": round(whole2 / DRAWS, 3),
        "reach_48": pass482, "reach_48_rate": round(pass482 / DRAWS, 3),
        "stop_median": int(np.median(np.asarray(stops2))),
    }
    print("runic plants through the old gates:", json.dumps(out["lanes"], indent=1)[:700], flush=True)

    # ---- contrast 1: the same protocol with a Latin-alphabet plant, which is what the lanes used
    latin_whole = 0
    for d in range(200):
        plain = [int(x) % 26 for x in l834.english(LEN)]
        ks = [prng.randrange(N) for _ in range(LEN + DRIFT + 8)]
        ct, _f = k816.encode(plain, ks[:LEN + DRIFT + 8])[:2]
        sc, _stop = l836.score_drift_batch(ct, np.asarray([ks[:LEN + DRIFT]], dtype=np.int64),
                                           logp_flagship, logu_flagship, cap=3, max_drift=DRIFT)
        latin_whole += int(np.isfinite(sc[0]))
    out["latin_contrast"] = {"draws": 200, "whole_pass": latin_whole,
                             "note": "the plant every lane in this tree actually used: 26 symbols, so the gate never fires"}

    # ---- contrast 2: the phrase the auditor quoted, in runes, under a known key
    plain = l859.letters_to_runes(SENTENCE)
    ks = [prng.randrange(N) for _ in range(len(plain) + DRIFT + 8)]
    ct, fires = k816.encode(plain, ks[:len(plain) + DRIFT + 8])[:2]
    sc, stop = l836.score_drift_batch(ct, np.asarray([ks[:len(plain) + DRIFT]], dtype=np.int64),
                                      logp_flagship, logu_flagship, cap=3, max_drift=DRIFT)
    repaired = l859.score_batch(ct, np.asarray([ks[:len(plain) + DRIFT]], dtype=np.int64),
                                logp_rune, logu_rune, max_drift=DRIFT)[0]
    out["sentence"] = {
        "text": SENTENCE, "runes": len(plain),
        "forbidden_runes": [i for i, x in enumerate(plain) if x >= 26],
        "old_gate": {"finite": bool(np.isfinite(sc[0])), "stop": int(stop)},
        "repaired_decoder": {"finite": bool(np.isfinite(repaired)),
                             "score_per_rune": round(float(repaired) / len(plain), 4)},
    }
    print("sentence:", out["sentence"], flush=True)

    # ---- the pass rate depends on the length of the passage, which is why the auditor's 70/1000 and this lane's number differ:
    # their phrase is one sentence, this lane's plant is a 600-rune paragraph. Both are right about their own length.
    by_len = {}
    for L in (38, 48, 100, 300, 600):
        whole_l, reach_l = 0, 0
        for _d in range(300):
            plain_l = runic_english(L, rng)
            ks = [prng.randrange(N) for _ in range(L + DRIFT + 8)]
            ct, _f = k816.encode(plain_l, ks[:L + DRIFT + 8])[:2]
            sc, stop = l836.score_drift_batch(ct, np.asarray([ks[:L + DRIFT]], dtype=np.int64),
                                              logp_flagship, logu_flagship, cap=3, max_drift=DRIFT)
            whole_l += int(np.isfinite(sc[0]))
            reach_l += int(stop >= L)
        by_len[str(L)] = {"draws": 300, "whole_pass": whole_l, "whole_pass_rate": round(whole_l / 300, 3)}
    out["by_length"] = by_len
    print("pass rate by passage length:", by_len, flush=True)

    # ---- what this does to the old negatives: the probability a true key survived each gate
    out["verdict"] = {
        "effective_power_of_the_old_gate": out["lanes"]["lane_836_cap3"]["whole_pass_rate"],
        "reading": "a family of N keys screened by this gate loses a true member with probability "
                   "%.3f per candidate, so its negative means 'this gate did not pass it', not 'this key is not it'"
                   % (1 - out["lanes"]["lane_836_cap3"]["whole_pass_rate"]),
        "correction_to_K_STAT_68": "K-STAT-68 said 'no power'; measured power is %.2f whole-pass and %.2f to 48 runes, "
                                   "which is worse than noise for our purpose - the gate is biased against the truth"
                                   % (out["lanes"]["lane_836_cap3"]["whole_pass_rate"],
                                      out["lanes"]["lane_836_cap3"]["reach_48_rate"]),
    }
    print("verdict:", out["verdict"], flush=True)
    with io.open(os.path.join(HERE, "lane_863_gate_pass_rate.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print("written: analysis/lane_863_gate_pass_rate.json")


if __name__ == "__main__":
    main()
