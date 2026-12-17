"""Lane 946 - is there a second transcription? The evidence behind the 86 doublets.

Every lane downstream of the doublet law rests on one number set that was read
off a *transcription*, not off the page: 86 adjacent repeats in 12 955 pairs.
Lane 944 now checks that against the render on the pages the render covers.  This
lane asks the prior question - how many independent transcriptions exist in
public use at all - because if the answer is one, then "the community agrees"
is a statement about a single reading, and the render is the only second witness.

It fetches the two masters that public tooling actually reads:

    Taiiwo/cicada                     cicada/liber_primus.txt
    rtkd/iddqd  (commit f2267b0)      liber-primus__transcription--master.txt

which is the file `open-liber-primus` pins in `corpus/SOURCE.json`, and reports
for each: rune count, the doublet count, and the per-rune agreement with our own
corpus at every offset.  It also records the cross-check that project publishes,
because that cross-check is the honest statement of the situation: the two files
share a lineage, so their agreement is consistency, not confirmation.

Nothing here decides anything about the key.  It prices the evidence.
"""

import hashlib
import io
import json
import os
import sys
import urllib.request

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus_canonical as cc

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_946_transcription_lineage.json")
RUNES = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
IDX = {c: i for i, c in enumerate(RUNES)}

SOURCES = [
    {"name": "Taiiwo/cicada",
     "url": "https://raw.githubusercontent.com/Taiiwo/cicada/master/cicada/liber_primus.txt"},
    {"name": "rtkd/iddqd (pinned commit f2267b0, the file open-liber-primus pins)",
     "url": "https://raw.githubusercontent.com/rtkd/iddqd/"
            "f2267b0c2f1e1d2662806b90b9c3a2953b3a7023/"
            "liber-primus__transcription--master/liber-primus__transcription--master.txt"},
]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "lane-946"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return r.read()


def to_indices(raw):
    text = raw.decode("utf-8", "replace")
    return np.array([IDX[c] for c in text if c in IDX], dtype=np.int64)


def best_offset(master, corpus):
    probe = min(400, len(corpus))
    best = (None, -1.0)
    for s in range(0, max(1, len(master) - probe + 1)):
        a = float((master[s:s + probe] == corpus[:probe]).mean())
        if a > best[1]:
            best = (s, a)
    return best


def main():
    runes, _ = cc.load()
    o = np.asarray(runes, dtype=np.int64)
    out = {"lane": "946", "corpus": {"runes": len(o), "doublets": int((o[1:] == o[:-1]).sum())},
           "sources": [],
           "open_liber_primus_cross_check": None}
    for src in SOURCES:
        try:
            raw = fetch(src["url"])
        except Exception as e:
            out["sources"].append({"name": src["name"], "error": str(e)})
            continue
        m = to_indices(raw)
        entry = {"name": src["name"], "url": src["url"],
                 "sha256_file": hashlib.sha256(raw).hexdigest(),
                 "runes": int(len(m)),
                 "doublets": int((m[1:] == m[:-1]).sum()),
                 "sha256_indices": hashlib.sha256(m.tobytes()).hexdigest()}
        off, agree = best_offset(m, o)
        entry["best_offset"] = int(off) if off is not None else None
        entry["first_400_agreement"] = round(float(agree), 6)
        if off is not None:
            w = m[off:off + len(o)]
            if len(w) == len(o):
                entry["window_agreement"] = round(float((w == o).mean()), 6)
                entry["window_mismatches"] = int((w != o).sum())
                entry["window_sha256_indices"] = hashlib.sha256(w.tobytes()).hexdigest()
                entry["prefix"] = int(off)
                entry["suffix"] = int(len(m) - off - len(o))
        out["sources"].append(entry)

    try:
        ck = fetch("https://raw.githubusercontent.com/open-liber-primus/"
                   "open-liber-primus.github.io/main/corpus/SOURCE.json")
        out["open_liber_primus_cross_check"] = json.loads(ck.decode("utf-8", "replace"))
    except Exception as e:
        out["open_liber_primus_cross_check"] = {"error": str(e)}

    with io.open(OUT, "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, sort_keys=True, ensure_ascii=False)
        fh.write("\n")

    for s in out["sources"]:
        if "error" in s:
            print("%s: ERROR %s" % (s["name"], s["error"]))
            continue
        print("%s: %d runes, %d doublets, offset %s, window agreement %s (%s mismatches)" % (
            s["name"], s["runes"], s["doublets"], s.get("best_offset"),
            s.get("window_agreement"), s.get("window_mismatches")))
    ck = out["open_liber_primus_cross_check"]
    if isinstance(ck, dict) and "cross_check" in ck:
        print("open-liber-primus on its own pair: %s" % ck["cross_check"].get("result"))
        print("  and its caveat: %s" % ck["cross_check"].get("caveat"))
    print("artifact -> %s" % os.path.basename(OUT))


if __name__ == "__main__":
    main()
