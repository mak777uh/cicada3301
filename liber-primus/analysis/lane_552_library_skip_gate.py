"""Lane 552: does the library lane's own screen survive the interrupter convention?

Row B of the plan says the library running key is the first family to re-read with F skipped.  Before spending 224 s a page
on 54 pages, the cheap question: the lane's stage 1 is a *rigid* difference between the ciphertext and the key text at every
offset.  If the body's F runes consume no keystream, then the ciphertext the screen sees is the F-stripped core, and the key
text must also be F-stripped - and the screen has to keep the true offset through both changes.  If it does not, the leg
needs a skip-aware screen rather than a re-run.

Plant, both conventions, same key text and same true offset:
  as-is        ciphertext with Fs in place, key text as-is, screen as shipped
  skip-aware   F-stripped ciphertext, F-stripped key text, screen as shipped
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
import lane_477_drift_decode as l477  # noqa: E402
import lane_520_families as l520  # noqa: E402
import pscreen  # noqa: E402
import lane_529_texts_fast as l529  # noqa: E402

N = 29
F = 0
OUT = os.path.join(HERE, "lane_552_library_skip_gate.json")


def load_text(name="kjv.txt"):
    path = os.path.join(ROOT, "data", name)
    per = {"F": "F", "U": "U", "V": "U", "O": "O", "R": "R", "C": "C", "K": "C", "G": "G", "W": "W", "H": "H",
           "N": "N", "I": "I", "J": "J", "P": "P", "X": "X", "S": "S", "Z": "S", "T": "T", "B": "B", "E": "E",
           "M": "M", "L": "L", "D": "D", "A": "A", "Y": "Y", "Q": "C"}
    import lp.gematria as gp
    idx, buf = [], ""
    with open(path, errors="ignore") as fh:
        for ch in fh.read(400000):
            up = ch.upper()
            if up in per:
                buf += per[up]
                if len(buf) >= 2:
                    idx.extend(gp.keyword_to_indices(buf))
                    buf = ""
            if len(idx) >= 300000:
                break
    return np.asarray(idx, dtype=np.int64)


def main():
    QLOG = pscreen.mixture()
    pages = l520.pages_ct()
    ct_page = np.asarray(pages[45], dtype=np.int64)
    core = np.asarray([v for v in ct_page if v != F], dtype=np.int64)
    mask = [1 if v == F else 0 for v in ct_page]
    text = load_text()
    text_core = np.asarray([v for v in text if v != F], dtype=np.int64)
    true_offset = 400
    pt = np.asarray(l477.cleartext(2400), dtype=np.int64)[:len(ct_page)]

    out = {"page": 45, "n_full": int(len(ct_page)), "n_core": int(len(core)), "true_offset": true_offset,
           "key_text": "kjv.txt", "arms": {}}

    # as-is: F is a normal rune everywhere
    key_full = text[true_offset:true_offset + len(ct_page) + 80]
    ct_full = (pt + key_full[:len(pt)]) % N
    arr, span = l529.stage1(ct_full, text, +1, QLOG)
    rank_asis = int((arr > arr[true_offset]).sum()) if span > true_offset else None
    out["arms"]["as_is"] = dict(span=int(span), rank_of_true=rank_asis, kept=bool(rank_asis == 0) if rank_asis is not None else None,
                                true_score=round(float(arr[true_offset]), 4) if span > true_offset else None)
    print("as-is      : span %6d  rank of true offset %s  score %.4f"
          % (span, rank_asis, out["arms"]["as_is"]["true_score"] or float("nan")), flush=True)

    # skip-aware: F consumes nothing, so both sides are stripped
    pt_core = np.asarray([v for v in pt if v != F], dtype=np.int64)[:len(core)]
    key_core = text_core[true_offset:true_offset + len(core) + 80]
    ct_core = (pt_core + key_core[:len(pt_core)]) % N
    arr2, span2 = l529.stage1(ct_core, text_core, +1, QLOG)
    rank_skip = int((arr2 > arr2[true_offset]).sum()) if span2 > true_offset else None
    out["arms"]["skip_aware"] = dict(span=int(span2), rank_of_true=rank_skip,
                                     kept=bool(rank_skip == 0) if rank_skip is not None else None,
                                     true_score=round(float(arr2[true_offset]), 4) if span2 > true_offset else None)
    print("skip-aware : span %6d  rank of true offset %s  score %.4f"
          % (span2, rank_skip, out["arms"]["skip_aware"]["true_score"] or float("nan")), flush=True)

    out["verdict"] = ("the screen survives the convention and the leg is a re-run"
                      if out["arms"]["skip_aware"]["kept"] else
                      "the screen drops the true offset under the skip convention: the leg needs a skip-aware screen, not a re-run")
    json.dump(out, open(OUT, "w"), indent=2, sort_keys=True)
    print("\n" + out["verdict"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
