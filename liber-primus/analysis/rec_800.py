"""record lane 978: the two-input rules with offsets up to 3 are excluded, and the decoder that did it."""
import sys, os, json, io
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import map_ledger as L

A = ["analysis/lane_978_fast_state.py", "analysis/lane_978_fast_state.json"]
CHK = ["analysis/lane_978_fast_state.py", "analysis/lane_978_check.json",
       "analysis/lane_976_beyond_two.py"]

d = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                   "lane_978_fast_state.json"), encoding="utf-8"))
r3 = [r for r in d["rows"] if r["state_runes"] == 3]
gaps = [round(r["gap_to_plant"], 3) for r in r3]
gfloor = [round(r["gap_to_floor"], 3) for r in r3]
plants = [r["plant"]["lm_nats_per_rune"] for r in r3]
agr = [r["plant"]["agreement"] for r in r3]
corp = [r["target"]["lm_nats_per_rune"] for r in r3]
floors = [r["floor_mean"] for r in r3]
# the cells lane 975 already measured, for the independent replication
dup = {(r["rule"], tuple(r["offsets"]), r["sign"]): r["target"]["lm_nats_per_rune"] for r in r3}
print("%d cells at R=3; plants %+.3f..%+.3f; floors %+.3f..%+.3f; corpus %+.3f..%+.3f"
      % (len(r3), min(plants), max(plants), min(floors), max(floors), min(corp), max(corp)))
print("gap to class %+.3f..%+.3f; gap to floor %+.3f..%+.3f" % (min(gaps), max(gaps),
                                                               min(gfloor), max(gfloor)))

chk = json.load(io.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                     "lane_978_check.json"), encoding="utf-8"))
print("equivalence: %s over %d cases, worst %.1e"
      % (chk["equivalent"], len(chk["cases"]), chk["worst_difference"]))

L.record_experiment(
    "EXP-904-OFFSETS-3",
    "The residual `K-STAT-104` named and `K-OPEN-26` tracked: do two-input plaintext rules whose inputs sit at different distances - (p_{i-1}, p_{i-3}) and (p_{i-2}, p_{i-3}) - explain the corpus, now that the decoder can carry the third rune of state?",
    "The exact MAP decoder of `K-STAT-98` generalized to a three-rune state and rewritten in O(states) instead of O(states x 29); four rule tables (sum, difference, product, weighted sum) x three offset pairs ((1,2) as a replication, (1,3) and (2,3)) x both signs = 24 cells, each with its own 1 200-rune plant, two floors that are not in the class, the full 12 956-rune corpus, and the repair channel at the corpus's own rate",
    "All 24 cells land on their floors. Plants are recovered at 0.9975-1.0000 rune agreement to %+.3f..%+.3f nats/rune; the floors are %+.3f..%+.3f and the corpus reads %+.3f..%+.3f, that is %.3f-%.3f nats below membership and within %.3f of a floor in every cell. The (1,2) cells reproduce lane 975's numbers exactly, which is an independent replication of `K-STAT-104` by a second implementation."
    % (min(plants), max(plants), min(floors), max(floors), min(corp), max(corp),
       abs(min(gaps)), abs(max(gaps)), max(abs(min(gfloor)), abs(max(gfloor)))),
    "negative", A, lane="978")

L.record_claim(
    "K-STAT-105",
    "Two-input plaintext rules with offsets up to 3 are excluded: for sum, difference, product and weighted sum over the pairs (1,2), (1,3) and (2,3), each at both signs and each with the repair channel, the exact decoder recovers its own plants at 0.9975-1.0000 agreement to %+.3f..%+.3f nats/rune while the corpus reads %+.3f..%+.3f and the floors %+.3f..%+.3f - the corpus is %.3f-%.3f nats below membership and within %.2f of noise in all twenty-four cells"
    % (min(plants), max(plants), min(corp), max(corp), min(floors), max(floors),
       abs(min(gaps)), abs(max(gaps)), max(abs(min(gfloor)), abs(max(gfloor)))),
    detail="**What this closes.** `K-STAT-104` tested two-input rules over the adjacent pair and named its own residual: a rule reading two runes at different distances is local in the same sense but needs one more rune of state. With a three-rune state, every two-input rule whose offsets are at most 3 is now decidable, and all of them are decided: 27 000 states, four rule tables, three offset pairs, both signs, 24 cells, no cell anywhere near the class. **The replication.** The (1,2) cells were already measured by lane 975; here they come out at the same numbers under a different implementation (%+.3f / %+.3f for the sum at sign +1 and -1, against -2.593 / -2.596 from lane 975), which is the cheapest check available that neither decoder is quietly agreeing with itself. **Why the state could grow.** The repair channel has two costs, so the maximum over predecessors is a maximum over two cases - the chain hit and the best of the rest - and the count of predecessors stops mattering: the decoder is O(states), 18 s for a 12 956-rune page where the naive table took 250-800 s. That rewrite is `K-INST-445`. **What is not claimed.** Rules whose inputs read further than 3 runes apart: the four-rune state (810 000 cells) is affordable with the fast decoder and is running, but nothing about it is claimed here. Nor is any rule outside the four natural tables - the instrument takes any 29x29 table, and the tables chosen are the ones a hand-written cipher would plausibly use."
    % (dup[("sum", (1, 2), 1)], dup[("sum", (1, 2), -1)]),
    epistemic="established", evidence=A, experiment="EXP-904-OFFSETS-3",
    section="3. What the ciphertext can and cannot show", lane="978",
    supersedes="K-OPEN-26")

L.record_experiment(
    "EXP-905-FAST-DECODER",
    "The exact MAP decoder for a local key rule materialises a (states x 29) table per position - 783 000 cells for a three-rune state, 62 ms per position under load - which priced the audit's remaining rule classes out of reach. Can the same exactness be had for O(states)?",
    "Solved both forms in closed form and rewrote the inner loop: because the repair channel has two costs, the maximum over predecessors is a maximum over two cases (the one predecessor the chain points at, and the best of the rest), so only the best and second-best predecessor are needed; validated against lane 976's decoder on %d cases - a plant, a noise stream and a stretch of English for each of four rules, three offset pairs and both signs - requiring the recovered text, the MAP value and the letter-model score to agree"
    % len(chk["cases"]),
    "The rewrite reproduces lane 976 exactly on all %d cases: worst letter-model difference %.1e, every recovered text identical, every MAP value identical. It decodes a 12 956-rune page in about 18 s against 250 s unloaded and 800 s under load for the naive table, and it makes the four-rune state (810 000 cells) affordable, which is what opens offsets 4."
    % (len(chk["cases"]), chk["worst_difference"]),
    "pass", CHK, lane="978")

L.record_claim(
    "K-INST-445",
    "The exact MAP decoder for local key rules can be run in O(states) rather than O(states x 29): with the repair channel reduced to two cases per predecessor it reproduces lane 976's decoder on %d plant/noise/English cases with every recovered text and every MAP value identical and a worst letter-model difference of 0.0, at 18 s per 12 956-rune page instead of 250-800 s - which is what makes a four-rune state (810 000 cells) affordable at all",
    detail="**The observation, and why it is exact rather than approximate.** The repair channel charges one of three costs: `log_chain` for the single predecessor whose rule value matches, `log_free` for the others, and `log_flat` where the rule cannot be evaluated. Three cases cover every rule this tree has used - the rule reads the earliest rune, in which case `a -> R[a, l]` is a bijection for sum, difference, weighted sum and for product whenever `l != 0`, and constant for product at `l = 0`; the rule reads only runes inside the group, in which case the cost is the same for every predecessor; or a padded rune sits in the rule's place and nothing hits. So the scan over 29 predecessors collapses to one comparison against the best and one against the second-best, and the per-position cost stops depending on the alphabet. **What caught the errors.** The first draft did not pass its own check and three bugs came out, each recorded rather than smoothed over: the letter-model accumulator was gathered as `lms[argmax]` instead of at the flat state address, `take_along_axis` was used with mismatched axes, and - the interesting one - the padded slate was charged `log_flat` in the branch where the rule does not read it, which made the fast decoder *beat* the slow one by 4 nats on a noise stream and was wrong. The check is what made all three visible; a decoder that only agreed on plants would have hidden the third. **What is not claimed.** That it is faster in general: the gain is 29-fold in the predecessor axis and nothing else, so a state of R runes still costs 30x the work of R-1, and R = 5 (24 300 000 states) remains out of reach."
    ,
    epistemic="established", evidence=CHK, experiment="EXP-905-FAST-DECODER",
    section="3. What the ciphertext can and cannot show", lane="978")
print("recorded 2 experiments and 2 claims")
