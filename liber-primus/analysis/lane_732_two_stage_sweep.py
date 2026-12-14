"""The keyword sweep tiers 2 and 3 never got: two stages, both calibrated on the solved tier.

Why this sweep is different from the one that was withheld. That sweep used a quadgram beam that could not recover tier 1 from a
list containing MARIGOLD, so its silence about tiers 2 and 3 said nothing. This one is calibrated twice: the word model ranks
MARIGOLD first of 57 candidates with a 1.7-nat gap at full width (EXP-635), and at the cheap setting of the first stage it still
ranks first by 5.1 nats (EXP-636), at a few thousandths of a second per candidate.

Stage one scores every lexicon word of length 4-12 on a withheld tier at that cheap setting and keeps the best 1 500; stage two
re-scores those at width 32 over the whole ciphertext, the setting that reproduced tier 1's exact shape. Candidates are ordered
commonest first, so an interrupted run is still a sweep of the most plausible keys; every candidate is appended to a results file.

    python3 analysis/lane_732_two_stage_sweep.py [width] [limit]
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
from lane_729_keyword_screen import decode_score, keyword  # noqa: E402

C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
STAGE2 = dict(width=32, limit=None)
KEEP = 1500


def cipher(tier):
    meta = com["tiers"][tier]
    return gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())


def read_words(name):
    path = os.path.join(ROOT, "data", name)
    if not os.path.exists(path):
        return []
    return [w.strip().upper() for w in open(path, encoding="utf-8") if w.strip().isalpha()]


def candidates():
    """commonest first: the top-10k list, then the 50k list, then everything else, each alphabetically"""
    seen, order = set(), []
    for name in ("words_top10k.txt", "words_freq50k.txt", "words_english.txt"):
        for w in sorted(set(read_words(name))):
            if 4 <= len(w) <= 12 and w not in seen:
                seen.add(w)
                order.append(w)
    return order


def main():
    width = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else 300
    C1 = cipher("1")
    t0 = time.time()
    truth = decode_score(C1, keyword("MARIGOLD"), width=width, limit=limit)
    per = (time.time() - t0)
    print("control on tier 1 at stage-1 settings (width %d, %d runes): MARIGOLD %+.3f, first call %.1fs"
          % (width, limit, truth, per), flush=True)
    words = candidates()
    print("%d candidates, ordered commonest first" % len(words), flush=True)
    for tier in ("2", "3"):
        C = cipher(tier)
        path = os.path.join(HERE, "lane_732_stage1_tier%s_w%d_l%d.jsonl" % (tier, width, limit))
        done = set()
        if os.path.exists(path):
            for line in open(path, encoding="utf-8"):
                try:
                    done.add(json.loads(line)["word"])
                except Exception:
                    pass
        t0 = time.time()
        with open(path, "a", encoding="utf-8") as fh:
            for i, w in enumerate(words):
                if w in done:
                    continue
                fh.write(json.dumps({"word": w, "score": decode_score(C, keyword(w), width=width, limit=limit)}) + "\n")
                if i % 5000 == 0:
                    fh.flush()
                    print("  tier %s stage1 %d/%d  %.0fs  %s %+.3f"
                          % (tier, i, len(words), time.time() - t0, w, json.loads(open(path).readlines()[-1])["score"]),
                          flush=True)
        rows = [json.loads(line) for line in open(path, encoding="utf-8")]
        rows.sort(key=lambda r: -r["score"])
        print("tier %s stage 1 done in %.0fs; best %s %+.3f" % (tier, time.time() - t0, rows[0]["word"], rows[0]["score"]),
              flush=True)
        path2 = os.path.join(HERE, "lane_732_stage2_tier%s.jsonl" % tier)
        if os.path.exists(path2):
            os.remove(path2)
        with open(path2, "a", encoding="utf-8") as fh:
            for r in rows[:KEEP]:
                fh.write(json.dumps({"word": r["word"],
                                     "score": decode_score(C, keyword(r["word"]), width=STAGE2["width"],
                                                           limit=STAGE2["limit"])}) + "\n")
        final = sorted((json.loads(line) for line in open(path2, encoding="utf-8")), key=lambda r: -r["score"])
        print("tier %s stage 2 top 12 (width %d, full length):" % (tier, STAGE2["width"]))
        for r in final[:12]:
            print("   %-12s %+.3f" % (r["word"], r["score"]), flush=True)
        json.dump({"tier": tier, "stage1": {"width": width, "limit": limit}, "top": final[:50]},
                  open(os.path.join(HERE, "lane_732_tier%s_top.json" % tier), "w"), indent=1)
    print("done")


if __name__ == "__main__":
    main()
