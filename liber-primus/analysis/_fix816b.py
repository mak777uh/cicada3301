import io

p = "analysis/lane_816_keytext_repair.py"
s = io.open(p, encoding="utf-8").read()

start = s.index('    if best:\n        out["verdict"] = {')
end = s.index('    with open(a.out, "w", encoding="utf-8", newline="\\n") as fh:')

new = '''    if not attempted:
        out["verdict"] = {"statement": "No keytext was long enough to score; nothing is claimed."}
    else:
        med = deaths[len(deaths) // 2] if deaths else None
        if died and not surv:
            stmt = (
                "With the repair carried, all %d candidate keytexts are rejected outright: none produces a single letter-valued plaintext path for more than "
                "%d runes, the median dying at %s, and %d of them at rune %d or earlier. That is a hard test rather than a score - a wrong keystream cannot "
                "even be spelled as letters through the corpus - and the plant, whose keystream is one of these texts, reads at %.1f per cent with %d fires, so "
                "the decoder is not the limit. Cost: %.2f s per candidate, %.1f per second, the whole set in %.1f s."
                % (len(attempted), max(deaths), med, sum(1 for d in deaths if d <= 20), min(20, max(deaths)), 100 * acc, plant_fires,
                   total_s / len(attempted), len(attempted) / total_s, total_s))
        elif surv:
            stmt = (
                "With the repair carried, %d of %d candidate keytexts survive the screen; the best is %s at %.1f with %d implied fires against "
                "shuffled-order nulls of %s. The plant reads at %.1f per cent with %d fires."
                % (len(surv), len(attempted), best["file"], best["score"], best["fires"], best["shuffled_nulls"], 100 * acc, plant_fires))
        else:
            stmt = "The keytext arms produced no readable outcome: %s." % str(rows[:3])
        out["verdict"] = {
            "statement": stmt,
            "what_it_settles": ("Re-tests a class that was measured without the fires, and re-tests it as a hard test rather than a score: under the repair model a "
                                "wrong keystream dies within a handful of runes because the plaintext must be a letter at every position and only a few drifts are "
                                "reachable. So the earlier keytext negatives can no longer be excused as decoder blindness - they are rejections by a decoder that "
                                "represents the corpus's own doublet law."),
            "caveat": ("Keytexts are read as letters a-z mapped to 0..25, the convention the earlier lanes used; another mapping of the same text is a different "
                       "keystream and is not covered. Drift is capped at %d, above the ~359 fires the deficit implies, with at most two fires per position. A "
                       "rejection is conditional on this corpus length, this mapping and this repair rate." % MAX_DRIFT),
        }

'''
s = s[:start] + new + s[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("rewrote the verdict for the all-rejected case")
