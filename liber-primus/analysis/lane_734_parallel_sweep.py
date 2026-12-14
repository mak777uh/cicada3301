"""The same screen, on sixteen cores: the sweep is a throughput problem, not a modelling one.

The single-process sweep scores 244 candidates a second, which is twenty-one minutes a tier - time bought with nothing. The screen
itself is embarrassingly parallel: every candidate keyword is scored against the same ciphertext and nothing is shared between
candidates but the read-only trie. This machine has sixteen cores, so the sweep is forked after the trie is built in the parent,
letting the workers share it copy-on-write, and results stream back as they finish.

Resumable: words already in the results file are skipped, so an interrupted run continues where it stopped.

    python3 analysis/lane_734_parallel_sweep.py [tier] [width] [limit] [procs]
"""
import json
import multiprocessing as mp
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
import prefixmodel  # noqa: E402
from lane_729_keyword_screen import decode_score, keyword  # noqa: E402

C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
CIPHER = {}


def cipher(tier):
    if tier not in CIPHER:
        meta = com["tiers"][tier]
        CIPHER[tier] = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
    return CIPHER[tier]


def read_words(name):
    path = os.path.join(ROOT, "data", name)
    if not os.path.exists(path):
        return []
    return [w.strip().upper() for w in open(path, encoding="utf-8") if w.strip().isalpha()]


def candidates():
    seen, order = set(), []
    for name in ("words_top10k.txt", "words_freq50k.txt", "words_english.txt"):
        for w in sorted(set(read_words(name))):
            if 4 <= len(w) <= 12 and w not in seen:
                seen.add(w)
                order.append(w)
    return order


def work(chunk):
    tier, width, limit, words = chunk
    C = cipher(tier)
    out = []
    for w in words:
        out.append((w, decode_score(C, keyword(w), width=width, limit=limit)))
    return out


def main():
    tier = sys.argv[1] if len(sys.argv) > 1 else "2"
    width = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 300
    procs = int(sys.argv[4]) if len(sys.argv) > 4 else 12
    prefixmodel.model()                      # build the trie here so the fork shares it copy-on-write
    cipher(tier)
    path = os.path.join(HERE, "lane_734_tier%s_w%d_l%d.jsonl" % (tier, width, limit))
    done = set()
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            try:
                done.add(json.loads(line)["word"])
            except Exception:
                pass
    words = [w for w in candidates() if w not in done]
    print("tier %s: %d candidates to score, %d processes, width %d over %d runes"
          % (tier, len(words), procs, width, limit), flush=True)
    if not words:
        print("nothing to do")
        return
    chunks = [(tier, width, limit, words[i:i + 400]) for i in range(0, len(words), 400)]
    t0 = time.time()
    n = 0
    with mp.get_context("fork").Pool(procs) as pool, open(path, "a", encoding="utf-8") as fh:
        for part in pool.imap_unordered(work, chunks):
            for w, sc in part:
                fh.write(json.dumps({"word": w, "score": sc}) + "\n")
            n += len(part)
            if n % 20000 < 400:
                fh.flush()
                print("  %d/%d  %.0fs  %.0f words/s" % (n, len(words), time.time() - t0, n / max(1e-9, time.time() - t0)),
                      flush=True)
    rows = [json.loads(line) for line in open(path, encoding="utf-8")]
    rows.sort(key=lambda r: -r["score"])
    print("done in %.0fs; scored %d" % (time.time() - t0, len(rows)))
    print("top 15:")
    for r in rows[:15]:
        print("   %-12s %+.3f" % (r["word"], r["score"]))
    json.dump(rows[:200], open(os.path.join(HERE, "lane_734_tier%s_top200.json" % tier), "w"), indent=1)


if __name__ == "__main__":
    main()
