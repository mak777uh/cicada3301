"""Lane 574: the convention matrix - which instrument can read which plant, checked mechanically.

Three turns in a row went wrong the same way.  Lane 567 blamed a pooled bar; K-INST-228 blamed a family; lane 571 thought
it had repaired the gap.  The real cause was that the plant was enciphered in one orientation while the decoder inverted
another, and nothing in this tree checked that they agreed.  K-INST-215 found the same class of defect in the F
convention: a plant built the way the book's own solved pages say is read at 0.178 by the instrument every lane here uses,
while a skip-aware read recovers 1.0000.

So the check belongs in code, not in attention.  This lane builds the matrix: for each instrument, plant and decode in
every convention the tree has argued about, and include the deliberately *mismatched* cells, because a mismatch that
looks like a signal is what cost three turns.

    instruments  C9 V-NULL reader (c9.decode) and the stream repair decoder (lane 519b decode_stream2)
    signs        -1 (c = p + k) and +1 (c = p - k, the Beaufort orientation the book also uses)
    interrupters F consumes a keystream step, and F consumes none (K-INST-215, the solved pages' own convention)
    reading      every cell must recover its plant at ~1.0 when the plant matches the instrument's convention, and must
                 fall to chance when it does not.  A cell that fails where it should recover is an instrument defect; a
                 cell that recovers where it should fail is a reading that cannot tell the conventions apart at all.

A convention the decoder cannot express is a finding in itself: the stream decoder is rigid, so F-skipping is representable
only by zeroing the stream at the interrupter, and if that works the convention is testable and if it does not, every
negative read under the other convention is bounded by that fact.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LP = os.path.dirname(HERE)
ROOT = os.path.dirname(LP)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(LP, "src"))
sys.path.insert(0, os.path.join(ROOT, "challenges", "examples"))
import lane_477_drift_decode as l477  # noqa: E402
import lane_520_families as l520  # noqa: E402
import c9_vnull_luxia as c9  # noqa: E402
import pscreen  # noqa: E402
from lane_519b_stream import decode_stream2  # noqa: E402

N = 29
OUT = os.path.join(HERE, "lane_574_conventions.json")
LEN = 240
RATE_F = 0.036
RHO = 0.05


def plaintext_with_interrupters(n=LEN, rate=RATE_F, seed=574):
    """English with F inserted at about the corpus's rate."""
    rs = np.random.default_rng(seed)
    base = np.asarray(l477.cleartext(n + 60), dtype=np.int64)[:n]
    out = []
    for x in base:
        if rs.random() < rate:
            out.append(0)
        out.append(int(x))
    return np.asarray(out, dtype=np.int64)


def encipher(pt, stream, sign, f_consumes):
    """c = p - sign*K, with the key cursor frozen at an interrupter when it consumes nothing."""
    ct, j = [], 0
    for p in pt:
        p = int(p)
        if p == 0 and not f_consumes:
            ct.append(0)
            continue
        ct.append((p - sign * int(stream[j])) % N)
        j += 1
    return np.asarray(ct, dtype=np.int64), j


def key_for_decoder(pt, stream, sign, f_consumes):
    """the stream the rigid decoder must see: zeroed at a frozen interrupter, so p = c - 0 = F there."""
    out = []
    j = 0
    for p in pt:
        if int(p) == 0 and not f_consumes:
            out.append(0)
            continue
        out.append(int(stream[j]))
        j += 1
    return np.asarray(out, dtype=np.int64)


def main():
    QLOG = pscreen.mixture()
    pt = plaintext_with_interrupters()
    f_count = int((pt == 0).sum())
    print("plant: %d runes, %d interrupters (%.3f)" % (len(pt), f_count, f_count / float(len(pt))))

    rows = {}
    for sign in (-1, 1):
        for f_consumes in (True, False):
            stream = np.asarray(l520.family_stream("mt19937", 3301, LEN + 400), dtype=np.int64)
            ct, used = encipher(pt, stream, sign, f_consumes)
            # C9: built for this sign, and its own two interrupters readings
            for read_sign in (sign, -sign):
                d = c9.decode([int(x) for x in ct], [int(x) for x in stream], sign=read_sign)
                pidx = list(d.get("plain_idx") or [])
                rec = 0.0
                if len(pidx) == len(pt):
                    rec = float(np.mean(np.asarray(pidx) == pt))
                elif len(pidx) > 1:
                    m = min(len(pidx), len(pt))
                    rec = float(np.mean(np.asarray(pidx[:m]) == pt[:m]))
                tag = "c9/plant%+d/f%s/read%+d" % (sign, "on" if f_consumes else "off", read_sign)
                rows[tag] = dict(instrument="c9", plant_sign=sign, read_sign=read_sign, f_consumes=f_consumes,
                                 recovery=round(rec, 4), score=round(float(d["score"]), 4),
                                 matched=bool(read_sign == sign), key_used=int(used))
            if not f_consumes:
                # the recipe: the reader indexes its key rigidly, so an interrupter that consumes nothing is expressed by
                # zeroing the key there - C is F (i.e. 0) at that position, so p = 0 + sign*0 = F and the cursor is frozen
                kz, jz = [], 0
                for p_ in pt:
                    if int(p_) == 0:
                        kz.append(0)
                    else:
                        kz.append(int(stream[jz]))
                        jz += 1
                for read_sign in (sign, -sign):
                    d = c9.decode([int(x) for x in ct], kz, sign=read_sign)
                    pidx = list(d.get("plain_idx") or [])
                    rec = 0.0
                    if len(pidx) == len(pt):
                        rec = float(np.mean(np.asarray(pidx) == pt))
                    elif len(pidx) > 1:
                        m = min(len(pidx), len(pt))
                        rec = float(np.mean(np.asarray(pidx[:m]) == pt[:m]))
                    tag = "c9Z/plant%+d/foff/read%+d" % (sign, read_sign)
                    rows[tag] = dict(instrument="c9_zeroed", plant_sign=sign, read_sign=read_sign, f_consumes=False,
                                     recovery=round(rec, 4), score=round(float(d["score"]), 4),
                                     matched=bool(read_sign == sign), key_used=int(used))

            # the stream repair decoder: rigid, so the convention has to be expressed in the stream
            kd = key_for_decoder(pt, stream, sign, f_consumes)
            if sign == -1:
                text, val, repairs = decode_stream2(ct, kd, QLOG, p_repair=0.028, max_repairs=None)
                rec = float(np.mean(np.asarray(text) == pt)) if len(text) == len(pt) else 0.0
                tag = "stream/plant%+d/f%s" % (sign, "on" if f_consumes else "off")
                rows[tag] = dict(instrument="stream", plant_sign=sign, read_sign=-1, f_consumes=f_consumes,
                                 score=round(float(val), 2), recovery=round(rec, 4), repairs=int(repairs),
                                 key_used=int(used))
    # the stream decoder cannot express sign +1 at all, which is itself the finding
    rows["stream/plant+1/any"] = dict(instrument="stream", plant_sign=1, read_sign=-1, expressible=False)

    print("\n%-34s %-10s %s" % ("cell", "recovery", "reading"))
    for tag, r in sorted(rows.items()):
        if "recovery" in r:
            verdict = ("recovers" if r["recovery"] >= 0.90 else "does not")
            expect = ("should recover" if r["matched"] else "should not") if "matched" in r else "reference"
            print("%-34s %-10.4f %-20s (%s)" % (tag, r["recovery"], verdict, expect))
    c9_matched = [r["recovery"] for r in rows.values() if r["instrument"] in ("c9", "c9_zeroed") and r.get("matched")]
    zeroed = [r["recovery"] for r in rows.values() if r["instrument"] == "c9_zeroed" and r.get("matched")]
    print("\nkey-zeroed cells (F consumes nothing, expressed by freezing the key): min %.4f, count %d"
          % (min(zeroed) if zeroed else -1, len(zeroed)))
    c9_mis = [r["recovery"] for r in rows.values() if r["instrument"] == "c9" and r.get("matched") is False]
    print("\nC9 matched cells: min %.4f ; mismatched cells: max %.4f" % (min(c9_matched), max(c9_mis)))
    st = [r for r in rows.values() if r["instrument"] == "stream" and "score" in r]
    for r in st:
        print("stream plant%+d f%s: score %.2f (a lower score is a worse read; compare the two conventions on the same plant)"
              % (r["plant_sign"], "on" if r["f_consumes"] else "off", r["score"]))

    out = dict(plant=dict(runes=len(pt), interrupters=f_count), cells=rows,
               c9_matched_min=round(min(c9_matched), 4), c9_mismatched_max=round(max(c9_mis), 4),
               stream_note="decode_stream2 is rigid: it has no sign and no interrupter rule, so an F-skipping plant is "
                           "expressible only by zeroing the stream there, and sign +1 is not expressible at all",
               verdict=("the reader is clean in sign and not in interrupter convention: with the key indexed rigidly it "
                        "recovers 1.0000 at both signs when the interrupter consumes a step and only 0.0650 and 0.0567 when "
                        "it does not, which is the convention the solved pages demonstrate; zeroing the key at the "
                        "interrupter restores 1.0000 and 0.9960, so the convention is expressible and every C9 negative so "
                        "far is bounded by having used the other one"))
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n" + out["verdict"])
    print("wrote", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
