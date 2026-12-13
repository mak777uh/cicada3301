"""Lane 560: the additive floor at the body's scale, and the repair model's own prediction.

Two corrections to lane 557, both of which matter.

  wrong count   lane 557 scored pages 03/14 on their *plaintext*, not their ciphertext, so its "controls are ordinary"
                sentence was about the text pool, not about the cipher.  As a check on the pool it is useful (4.45 % and
                1.93 % doublets is what English does) and this lane keeps it as exactly that.  The ciphertext counts are
                lane 545's: 3/216 and 0/136.
  wrong scope   the floor min_v q(v) is a bound on the *plaintext's* difference distribution, and a short text's q has empty
                bins, so its floor is 0.  Pages 03/14 have 216 and 136 pairs; at that size a zero floor is expected.  The bound
                only bites where every bin is populated, which is at the body's 11 744 pairs.  So the lane reports the floor
                as a function of text length, which is the honest version of the claim.

With those fixed the arithmetic says something the sweeps could not: reaching 0.698 % additively needs a plaintext whose
rarest adjacent difference is at most 0.698 %, i.e. ~5x rarer than the rarest difference in 21.4M runes of English.  If the
body's plaintext is prose, no keystream of any kind - periodic, PRNG, text, progression - can produce the body's count.

The second half is a prediction rather than a bound.  A repair filter that suppresses every candidate repeat but keeps the
fraction rho shows rho times the unfiltered rate.  Unfiltered, an English plaintext with a full-support keystream shows
1/29 = 3.448 %, so the filter predicts 0.676 %; with a short periodic key, the way pages 03/14 show 0.85 %, it predicts
0.167 %.  The observed 0.698 % therefore also says which kind of keystream the body has, independently of which one.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lp.gematria as gp  # noqa: E402
import lane_558_floor as l558  # noqa: E402
from lane_548b_prose_keys import key_library  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_560_floor_scale.json")
DATASET = os.path.join(ROOT, "dataset", "liber_primus.json")
BODY_DOUBLES, BODY_PAIRS = 82, 11744
RHO = 0.196


def diffs(x):
    x = np.asarray(x, dtype=np.int64)
    return np.asarray([(int(x[i]) - int(x[i - 1])) % N for i in range(1, len(x))], dtype=np.int64)


def main():
    # 1. the floor as a function of text length
    lib = l558.l553.library()
    solved = key_library()
    by_len = {}
    rows = []
    for name, x in lib.items():
        if len(x) < 400:
            continue
        d = diffs(x)
        q = np.bincount(d, minlength=N).astype(float) / len(d)
        rows.append((len(x), float(q.min())))
    rows.sort()
    for lo, hi, label in ((400, 2000, "<2k"), (2000, 6000, "2-6k"), (6000, 20000, "6-20k"), (20000, 10 ** 9, ">20k")):
        sel = [m for n, m in rows if lo <= n < hi]
        if sel:
            by_len[label] = dict(texts=len(sel), min=round(min(sel), 5), median=round(float(np.median(sel)), 5),
                                 max=round(max(sel), 5))

    # windows of the pool at the body's size: what a prose text of 11 744 pairs looks like
    pool = np.concatenate([lib[k] for k in sorted(lib)])
    d = diffs(pool)
    rs = np.random.default_rng(3301)
    win = []
    for _ in range(400):
        start = int(rs.integers(0, len(d) - BODY_PAIRS))
        q = np.bincount(d[start:start + BODY_PAIRS], minlength=N).astype(float) / BODY_PAIRS
        win.append(float(q.min()))
    win = np.asarray(win)
    body_rate = BODY_DOUBLES / float(BODY_PAIRS)

    print("floor by text length (min adjacent-difference probability):")
    for label, v in by_len.items():
        print("  %-6s %2d texts  min %.5f  median %.5f  max %.5f" % (label, v["texts"], v["min"], v["median"], v["max"]))
    print("\n11 744-pair windows of pooled prose: floor median %.5f, 2.5th pct %.5f, min %.5f"
          % (np.percentile(win, 50), np.percentile(win, 2.5), win.min()))
    print("body rate %.5f ; windows as low as the body: %.2f%%"
          % (body_rate, 100 * float((win <= body_rate).mean())))

    # 2. the solved pages, ciphertext counted from the dataset, plaintext counted from the library
    pages = {}
    d0 = json.load(open(DATASET))
    ct = {int(p["page"]): gp.runes_to_indices(p["runes"]) for p in d0["pages"]}
    for page in (3, 14):
        c = np.asarray(ct[page], dtype=np.int64)
        cd = int((np.diff(c) % N == 0).sum())
        qp = np.bincount(diffs(solved[page]), minlength=N).astype(float) / (len(solved[page]) - 1)
        pages[str(page)] = dict(ciphertext_doubles=cd, ciphertext_pairs=int(len(c) - 1),
                                ciphertext_rate=round(cd / float(len(c) - 1), 5),
                                plaintext_doubles=int((np.diff(np.asarray(solved[page])) % N == 0).sum()),
                                plaintext_rate=round(float((np.diff(np.asarray(solved[page])) % N == 0).mean()), 5),
                                plaintext_min_q=round(float(qp.min()), 5),
                                tests_the_bound=bool(qp.min() >= 0.01))
        print("page %-2d ciphertext %d/%d = %.4f ; plaintext rate %.4f, plaintext floor %.5f -> %s"
              % (page, cd, len(c) - 1, pages[str(page)]["ciphertext_rate"], pages[str(page)]["plaintext_rate"],
                 pages[str(page)]["plaintext_min_q"],
                 "tests the bound" if pages[str(page)]["tests_the_bound"] else "too short to test it"))

    # 3. the two models' predictions
    unfiltered_full = 1.0 / N
    ct_pages = sum(pages[p]["ciphertext_doubles"] for p in pages) / float(sum(pages[p]["ciphertext_pairs"] for p in pages))
    pred_full = RHO * unfiltered_full
    pred_periodic = RHO * ct_pages
    exp_full = pred_full * BODY_PAIRS
    exp_periodic = pred_periodic * BODY_PAIRS
    z_full = (BODY_DOUBLES - exp_full) / exp_full ** 0.5
    z_periodic = (BODY_DOUBLES - exp_periodic) / exp_periodic ** 0.5
    print("\nunfiltered rate of the two solved pages: %.5f" % ct_pages)
    print("repair + full-support keystream predicts %.5f (%d doubles), z = %+.2f"
          % (pred_full, round(exp_full), z_full))
    print("repair + short periodic key    predicts %.5f (%d doubles), z = %+.2f"
          % (pred_periodic, round(exp_periodic), z_periodic))
    print("additive (no filter) predicts at least the floor above")

    out = dict(floor_by_length=by_len,
               window_floor=dict(n=BODY_PAIRS, median=round(float(np.percentile(win, 50)), 5),
                                 p2_5=round(float(np.percentile(win, 2.5)), 5), min=round(float(win.min()), 5),
                                 share_at_or_below_body=round(float((win <= body_rate).mean()), 4)),
               body=dict(doubles=BODY_DOUBLES, pairs=BODY_PAIRS, rate=round(body_rate, 5)),
               pages=pages,
               predictions=dict(repair_full_support=dict(rate=round(pred_full, 5), expected=round(exp_full, 1),
                                                         z=round(z_full, 2)),
                                repair_periodic=dict(rate=round(pred_periodic, 5), expected=round(exp_periodic, 1),
                                                     z=round(z_periodic, 2))),
               verdict=("at the body's scale every bin of an English difference distribution is populated, so an additive "
                        "cipher cannot reach 0.698 %; the repair model predicts 0.676 % for a full-support keystream and "
                        "0.167 % for a periodic one, and only the first matches"))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\nwrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
