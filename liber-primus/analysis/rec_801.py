"""record lane 978's four-rune sweep: offsets 4 are closed on a 4 000-rune slice."""
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_978_fast_state.py", "analysis/lane_978_fast_state.json"]
d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "lane_978_fast_state.json"), encoding="utf-8"))
r4 = [r for r in d["rows"] if r["state_runes"] == 4]
pl = [r["plant"]["lm_nats_per_rune"] for r in r4]
ag = [r["plant"]["agreement"] for r in r4]
co = [r["target"]["lm_nats_per_rune"] for r in r4]
fl = [r["floor_mean"] for r in r4]
g1 = [r["gap_to_plant"] for r in r4]
g2 = [r["gap_to_floor"] for r in r4]
n = len(r4)
print("%d cells, plants %+.3f..%+.3f (%.4f..%.4f), floors %+.3f..%+.3f, corpus %+.3f..%+.3f"
      % (n, min(pl), max(pl), min(ag), max(ag), min(fl), max(fl), min(co), max(co)))
print("gap to class %+.3f..%+.3f; gap to floor %+.3f..%+.3f"
      % (min(g1), max(g1), min(g2), max(g2)))

L.record_experiment(
    "EXP-906-OFFSETS-4",
    "The last affordable state: with the O(states) decoder a four-rune state (810 000 cells) is reachable, so two-input rules whose pairs reach 4 runes apart - (1,4), (2,4), (3,4) - can be tested for the first time. Do they read the corpus?",
    "The same exact MAP decoder and the same cell design as `K-STAT-105`, at a four-rune state: four rule tables (sum, difference, product, weighted sum) x three offset pairs ((1,4), (2,4), (3,4)) x both signs = 24 cells, each with a 1 200-rune plant, two floors and the corpus; because a full-length pass costs 68.6 ms per position (889 s) the target and the floors are a contiguous 4 000-rune slice of the corpus, and every cell states its target length",
    "All 24 cells land on their floors. Plants are recovered at %.4f-%.4f agreement to %+.3f..%+.3f nats/rune; the floors on the same slice are %+.3f..%+.3f and the corpus slice reads %+.3f..%+.3f, that is %.3f-%.3f nats below membership and within %.3f of a floor in every cell."
    % (min(ag), max(ag), min(pl), max(pl), min(fl), max(fl), min(co), max(co),
       abs(min(g1)), abs(max(g1)), max(abs(min(g2)), abs(max(g2)))),
    "negative", A, lane="978")

L.record_claim(
    "K-STAT-106",
    "Two-input plaintext rules whose offsets reach 4 are excluded on a 4 000-rune slice: for sum, difference, product and weighted sum over the pairs (1,4), (2,4) and (3,4), both signs, with the repair channel, the exact decoder recovers its own plants at %.4f-%.4f agreement to %+.3f..%+.3f nats/rune while the corpus slice reads %+.3f..%+.3f against floors of %+.3f..%+.3f - %.3f-%.3f nats below membership and within %.3f of noise in all %d cells"
    % (min(ag), max(ag), min(pl), max(pl), min(co), max(co), min(fl), max(fl),
       abs(min(g1)), abs(max(g1)), max(abs(min(g2)), abs(max(g2))), n),
    detail="**What this adds to `K-STAT-105`.** The three-rune state covers offsets up to 3; the four-rune state covers (1,4), (2,4) and (3,4), and with the O(states) decoder of `K-INST-445` it costs 810 000 cells instead of 810 000 x 29, which is the difference between affordable and not. Twelve of the original twenty-four cells also ran at full corpus length by the naive route before being stopped; nothing from those unfinished cells is claimed here. **Why a slice, and what it costs the claim.** A full-length pass at this state is 68.6 ms per position, 889 s per stream, and twenty-four cells of three streams each is a nine-hour run; the target and both floors are therefore the first 4 000 runes of the corpus, and every cell records `target_runes: 4000`. The consequence is that the floors sit higher (a shorter stream gives the decoder less to work with: -2.469..-2.559 against -2.523..-2.605 at full length), so the margin to noise is quoted against those floors and not against the full-length ones. A member of the class would still read near -2.06 over four thousand runes - a difference of more than a thousand nats - so the negative does not rest on the slice being long. **What is not claimed.** Full-length numbers for this state, any rule outside the four tables, or any offset beyond 4: the five-rune state is 24 300 000 cells and out of reach without another idea, which is now the honest edge of this family."
    % (),
    epistemic="bounded", evidence=A, experiment="EXP-906-OFFSETS-4",
    section="3. What the ciphertext can and cannot show", lane="978")
print("recorded 1 experiment and 1 claim")
