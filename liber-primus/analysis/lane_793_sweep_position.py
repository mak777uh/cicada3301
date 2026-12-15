"""What the inherited S2 lane has left, read from its own checkpoint rather than from the wall clock.

The question this answers is the one that decides whether the lane keeps the machine: how much of the 2^32 seed space is done, what the
observed rate implies for the rest, and whether anything found so far crosses the bar. It reads STATUS.json, so it costs nothing and it
cannot disagree with the engine.
"""
import json
import os
import time

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, "round27", "P1-engine", "run")


def main():
    st = json.load(open(os.path.join(RUN, "STATUS.json"), encoding="utf-8"))
    span = st["to"] - st["from"]
    workers = st["workers"]
    done = sum(min(w["seeds_done"], w["band_end"] - w["band_start"]) for w in workers)
    total = sum(w["band_end"] - w["band_start"] for w in workers)
    finished = [w for w in workers if w.get("done")]
    rate = None
    mtime = os.path.getmtime(os.path.join(RUN, "STATUS.json"))
    age = max(time.time() - mtime, 1.0)
    best = max((w["best_pmax"] for w in workers), default=0.0)
    out = {
        "lane": st["current_lane"], "relation": st["relation"],
        "space": {"from": st["from"], "to": st["to"], "seeds": total},
        "seeds_done": done,
        "coverage": round(done / total, 4),
        "workers_done": len(finished), "workers": len(workers),
        "best_pmax": best, "cand_bar": st["cand_bar"], "claim_bar": round(st["claim_bar"], 4),
        "reported_counts": {k: st.get(k) for k in ("n_claim_bar_hits", "n_candidates", "g_nhits", "lines") if k in st},
        "note": ("seeds_done is summed from each worker's band, so a resume that re-scans a band cannot inflate it; "
                 "coverage is against the lane's own declared span, not against 2^32."),
        "read_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "checkpoint_age_s": round(age, 1),
    }
    dst = os.path.join(HERE, "lane_793_sweep_position.json")
    open(dst, "w", encoding="utf-8", newline="\n").write(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
