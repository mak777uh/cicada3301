"""The whole keyword pipeline for a withheld tier, in one command and about five minutes.

Standing rule in this repository now: if a run is going to take longer than fifteen minutes, the run is the problem. The screen is
embarrassingly parallel - every candidate is scored against the same read-only trie and the same ciphertext - so it runs forked
over the machine's cores after the trie is built in the parent, and a tier costs four minutes instead of twenty-one.

Stage one: every lexicon word of length 4-12 at width 4 over 300 printed runes, resuming from any earlier partial file, ordered
commonest first. Stage two: the best 1 500 re-scored at width 32 over the whole ciphertext. Stage three: the best 10 decoded with
paths carried and hashed against the tier's committed blocks, so a rank is turned into evidence in the same run.

    python3 analysis/lane_735_pipeline.py 2 [procs]
"""
import hashlib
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
from lane_727_word_end_paths import decode  # noqa: E402

C20 = os.path.join(HERE, "c20")
com = json.load(open(os.path.join(C20, "COMMITMENTS.json")))
S1 = dict(width=4, limit=300)
S2 = dict(width=32, limit=None)
KEEP = 1500
_C = {}


def cipher(tier):
    if tier not in _C:
        meta = com["tiers"][tier]
        _C[tier] = gp.runes_to_indices(open(os.path.join(C20, meta["cipher_file"]), encoding="utf-8").read())
    return _C[tier]


def read_words(name):
    path = os.path.join(ROOT, "data", name)
    return [w.strip().upper() for w in open(path, encoding="utf-8") if w.strip().isalpha()] if os.path.exists(path) else []


def candidates():
    seen, order = set(), []
    for name in ("words_top10k.txt", "words_freq50k.txt", "words_english.txt"):
        for w in sorted(set(read_words(name))):
            if 4 <= len(w) <= 12 and w not in seen:
                seen.add(w)
                order.append(w)
    return order


def work_screen(chunk):
    tier, width, limit, words = chunk
    C = cipher(tier)
    return [(w, decode_score(C, keyword(w), width=width, limit=limit)) for w in words]


def work_rescore(chunk):
    tier, words = chunk
    C = cipher(tier)
    return [(w, decode_score(C, keyword(w), width=S2["width"], limit=S2["limit"])) for w in words]


def merge_existing(tier):
    """every partial screen already on disk for this tier at the stage-one settings counts as done"""
    rows = {}
    for name in os.listdir(HERE):
        if name.startswith("lane_73") and "tier%s" % tier in name and "_w%d_l%d" % (S1["width"], S1["limit"]) in name \
                and name.endswith(".jsonl") and "stage2" not in name:
            for line in open(os.path.join(HERE, name), encoding="utf-8"):
                try:
                    r = json.loads(line)
                    rows[r["word"]] = r["score"]
                except Exception:
                    pass
    return rows


def main():
    tier = sys.argv[1] if len(sys.argv) > 1 else "2"
    procs = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    prefixmodel.model()
    cipher(tier)
    have = merge_existing(tier)
    words = [w for w in candidates() if w not in have]
    print("tier %s stage 1: %d already scored, %d to go, %d processes" % (tier, len(have), len(words), procs), flush=True)
    path = os.path.join(HERE, "lane_735_tier%s_stage1.jsonl" % tier)
    t0 = time.time()
    if words:
        chunks = [(tier, S1["width"], S1["limit"], words[i:i + 400]) for i in range(0, len(words), 400)]
        n = 0
        with mp.get_context("fork").Pool(procs) as pool, open(path, "a", encoding="utf-8") as fh:
            for part in pool.imap_unordered(work_screen, chunks):
                for w, sc in part:
                    fh.write(json.dumps({"word": w, "score": sc}) + "\n")
                n += len(part)
                if n % 40000 < 400:
                    fh.flush()
                    print("   %d/%d %.0fs %.0f/s" % (n, len(words), time.time() - t0, n / (time.time() - t0)), flush=True)
    stage1 = merge_existing(tier)
    for line in open(path, encoding="utf-8") if os.path.exists(path) else []:
        r = json.loads(line)
        stage1[r["word"]] = r["score"]
    print("tier %s stage 1 done: %d candidates in %.0fs" % (tier, len(stage1), time.time() - t0), flush=True)
    top = sorted(stage1.items(), key=lambda kv: -kv[1])[:KEEP]
    print("stage-1 maximum %s %+.3f (tier 1 control at these settings: MARIGOLD -10.057, next best -15.175)"
          % (top[0][0], top[0][1]), flush=True)
    t1 = time.time()
    path2 = os.path.join(HERE, "lane_735_tier%s_stage2.jsonl" % tier)
    if os.path.exists(path2):
        os.remove(path2)
    groups = [top[i:i + 50] for i in range(0, len(top), 50)]
    chunks = [(tier, [w for w, _ in g]) for g in groups]
    with mp.get_context("fork").Pool(procs) as pool, open(path2, "a", encoding="utf-8") as fh:
        for part in pool.imap_unordered(work_rescore, chunks):
            for w, sc in part:
                fh.write(json.dumps({"word": w, "score": sc}) + "\n")
    rows = sorted((json.loads(line) for line in open(path2, encoding="utf-8")), key=lambda r: -r["score"])
    print("tier %s stage 2 done in %.0fs; top 12 at width %d over the whole ciphertext:" % (tier, time.time() - t1, S2["width"]))
    for r in rows[:12]:
        print("   %-12s %+.3f" % (r["word"], r["score"]), flush=True)
    meta = com["tiers"][tier]
    slots = set(meta["block_hashes_padded"])
    C = cipher(tier)
    print("stage 3: block check on the top 10")
    out = []
    for r in rows[:10]:
        plain, sc, used = decode(C, keyword(r["word"]), width=200)
        h = [b for b in range(0, (len(plain) + 99) // 100)
             if hashlib.sha256("".join("%02d" % int(x) for x in plain[100 * b:100 * b + 100]).encode()).hexdigest() in slots]
        whole = hashlib.sha256("".join("%02d" % int(x) for x in plain).encode()).hexdigest()
        print("   %-12s blocks %2d of 19, whole %s | %s" % (r["word"], len(h), whole == meta["plaintext_sha256"],
                                                            gp.indices_to_translit(plain[:40])))
        out.append({"word": r["word"], "stage2_score": r["score"], "blocks": h,
                    "whole": whole == meta["plaintext_sha256"], "head": gp.indices_to_translit(plain[:120])})
    json.dump({"tier": tier, "stage1": S1, "stage2": S2, "top": out}, open(os.path.join(HERE, "lane_735_tier%s.json" % tier), "w"),
              indent=1)
    print("\nwrote lane_735_tier%s.json" % tier)


if __name__ == "__main__":
    main()
