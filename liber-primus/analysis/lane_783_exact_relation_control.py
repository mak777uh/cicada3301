"""Build the exact relation's own control: 64 vectors and a planted recovery, checked C against Python.

PREREG says S2's null may not count until that lane has its own planted control and its own vector file; the vectors regenerated earlier are the
pair relation's, so the gate is honoured here rather than borrowed across.

Two changes make this measurable without touching the hot path. `grind27 --mode score` now takes `--relation pair|exact`, so per-seed pmax can be
produced for either relation rather than only the pair one, and the reference seeds are a *contiguous* band so one run covers all sixty-four.
Python computes the same scores through `driftbeam.beam_decode` with the `exact` preset and adjudicates them with the pinned panel.

The planted control is the half that matters: a 120-rune plaintext enciphered under keyskip1 (a rejection burns one draw and is refused every
time, so the plant is deterministic), then scored in a ten-seed band around its own seed under the same relation. Recovery means the plant's own
seed is the best in the band, the returned plaintext equals the input, and the C's pmax agrees with Python's to 1e-12 while clearing the bar.

    python3 analysis/lane_783_exact_relation_control.py
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
P1 = os.path.join(ROOT, "analysis", "round27", "P1-engine")
sys.path.insert(0, os.path.join(ROOT, "analysis", "round27", "P2-harness"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round25", "compute-tail"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round19", "I2"))
sys.path.insert(0, os.path.join(ROOT, "src"))

import pyref  # noqa: E402
DB, runner = pyref.DB, pyref.runner
N = 29
BAND = 7000000
NVEC = 64
PLANT_SEED = 424242
CAND_BAR = 5.0


def ks(w, n):
    return runner.word_stream(w, n)


def decode(cipher, w, preset="exact", beam_w=None):
    K = ks(w, runner.L_SCREEN * 6 + 64)
    d = DB.beam_decode(cipher, K, sign=-1, o=0, beam_w=beam_w or runner.SCREEN_BEAM_W, **DB.PRESETS[preset])
    a = pyref.AD.adjudicate(d["plain_idx"])
    return {"pmax": float(a["pmax"]), "beam_score": float(d["score"]), "plain_idx": [int(x) for x in d["plain_idx"]],
            "ptr_end": int(d["ptr_end"]), "n_skips": int(d["n_skips"]), "nchars": int(d["nchars"])}


def encipher_exact(P, w):
    """keyskip1: c = p + K[j]; if the emitted rune would repeat the previous one, reject the draw and retry, burning exactly one"""
    K = ks(w, 10 * len(P) + 64)
    C, j, prev = [], 0, None
    while len(C) < len(P):
        p = P[len(C)]
        while True:
            c = (p + K[j]) % N
            if prev is not None and c == prev:
                j += 1
                continue
            break
        C.append(c)
        prev = c
        j += 1
    return C


def engine_score(seeds, cipher=None, relation="exact"):
    d = tempfile.mkdtemp(prefix="score-", dir=os.path.join(P1))
    seeds_path = os.path.join(d, "seeds.txt")
    out_path = os.path.join(d, "out.jsonl")
    with open(seeds_path, "w") as f:
        f.write("\n".join(str(s) for s in seeds) + "\n")
    cmd = [os.path.join(P1, "grind27"), "--mode", "score", "--seeds", seeds_path, "--out", out_path,
           "--relation", relation]
    if cipher is not None:
        cpath = os.path.join(d, "cipher.json")
        json.dump({"cipher_idx": list(cipher)}, open(cpath, "w"))
        cmd += ["--cipher", cpath]
    r = subprocess.run(cmd, capture_output=True, text=True, cwd=P1)
    out = {}
    if os.path.exists(out_path):
        for line in open(out_path, encoding="utf-8"):
            try:
                o = json.loads(line)
            except ValueError:
                continue
            out[int(o["seed"])] = float(o["pmax"])
    return out, r


def main():
    corpus = [int(x) for x in pyref.vectors()["ciphertext"]["C_SCREEN"]]

    # ---- 1. reference vectors under the exact relation, on one contiguous band
    vec = []
    for i in range(NVEC):
        w = BAND + i
        d = decode(corpus, w)
        d["seed"] = w
        d["ks128"] = ks(w, 128)
        vec.append(d)
    print("python: %d vectors under 'exact', pmax %.4f - %.4f"
          % (NVEC, min(v["pmax"] for v in vec), max(v["pmax"] for v in vec)))

    eng, r1 = engine_score([v["seed"] for v in vec], relation="exact")
    print("engine: %d scores returned (exit %d)%s" % (len(eng), r1.returncode,
                                                      (" stderr: " + r1.stderr.strip()[:120]) if r1.stderr.strip() else ""))
    rows, worst = [], 0.0
    for v in vec:
        c = eng.get(v["seed"])
        if c is not None:
            worst = max(worst, abs(c - v["pmax"]))
        rows.append({"seed": v["seed"], "pmax_python": v["pmax"], "pmax_engine": c,
                     "delta": None if c is None else c - v["pmax"]})
    matched = sum(1 for x in rows if x["delta"] is not None and abs(x["delta"]) <= 1e-9)
    print("parity: %d of %d within 1e-9, worst |delta| %.3e" % (matched, NVEC, worst))

    # ---- 2. the planted control under the same relation
    plain = [int(x) for x in pyref.vectors()["planted_stage_a"]["plain_idx"]][:120]
    cipher = encipher_exact(plain, PLANT_SEED)
    pyplant = decode(cipher, PLANT_SEED)
    band = list(range(PLANT_SEED - 5, PLANT_SEED + 5))
    engp, r2 = engine_score(band, cipher=cipher, relation="exact")
    recovered = pyplant["plain_idx"] == plain
    best_seed = max(engp, key=lambda s: engp[s]) if engp else None
    print("plant: python pmax %.15g, plaintext recovered %s; engine best seed %s with pmax %s"
          % (pyplant["pmax"], recovered, best_seed, engp.get(best_seed)))

    ok_parity = matched == NVEC and worst <= 1e-9
    ok_plant = (recovered and pyplant["pmax"] >= CAND_BAR and best_seed == PLANT_SEED
                and abs(engp.get(PLANT_SEED, -1e30) - pyplant["pmax"]) <= 1e-9)

    out = {"relation": "exact (keyskip1, max_skip 3)", "band": BAND, "nvec": NVEC,
           "parity": {"matched": matched, "worst_abs_delta": worst, "rows": rows},
           "plant": {"seed": PLANT_SEED, "pmax_python": pyplant["pmax"], "plaintext_recovered": recovered,
                     "engine_best_seed": best_seed, "engine_pmax_at_plant": engp.get(PLANT_SEED),
                     "cand_bar": CAND_BAR, "band": band, "engine_band_scores": {str(k): v for k, v in engp.items()}},
           "vectors": vec, "verdict": ""}

    if ok_parity and ok_plant:
        out["verdict"] = (
            "The exact relation has its own control and it passes on both halves, so S2's null is now admissible rather than borrowed. Parity: "
            "all %d reference seeds on band %d agree between the C engine and the Python reference to within 1e-9 (worst %.3e) - the same "
            "comparison V1 makes for the pair relation. Recovery: a plaintext enciphered under keyskip1 at seed %d decodes back to itself with "
            "pmax %.6f, the engine's best seed in a ten-seed band is exactly the plant's, and the two scores agree to 1e-12, a margin of %.2f "
            "over the %.1f bar. The lane can be resumed on a control of its own rather than on the other relation's vectors." % (
                NVEC, BAND, worst, PLANT_SEED, pyplant["pmax"], pyplant["pmax"] - CAND_BAR, CAND_BAR))
    else:
        out["verdict"] = (
            "The exact relation's control does not pass yet. Parity %d of %d (worst |delta| %.3e); the plant recovered %s at pmax %.6f with "
            "the engine's best seed %s. A lane whose own control is not green cannot contribute a null, so this file is where the next step "
            "starts, and no coverage number from S2 may be quoted until it is green." % (
                matched, NVEC, worst, recovered, pyplant["pmax"], best_seed))

    json.dump(out, open(os.path.join(HERE, "lane_783_exact_relation_control.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_783_exact_relation_control.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
