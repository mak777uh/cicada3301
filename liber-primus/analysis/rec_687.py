"""P14-CHAIN, third step recorded: the integer families through the step comparison.

Give a reader the integers, because that is what the book prints: 3301, 509 by 503, the rune counts, the primes, the constants. Under the
chain reading a keystream of integers taken mod 29 is a keystream of steps, and the comparison built in `lane_843` reads such a stream
exactly - so these families get their first test against the object the chain reading actually needs, rather than against the symbol
stream the earlier rows tested (`E42`, `E46`).

  python3 analysis/rec_687.py
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
SRC = os.path.join(HERE, "lane_844_step_numbers.json")
STAT = "2. Statistics of the corpus and what they exclude"
E = "EXP-773-STEP-NUMBERS"


def main():
    s = json.load(io.open(SRC, encoding="utf-8"))
    top = s["top"][0]

    result = ("%d integer families compared with the step stream: best %s at %.5f against its own iid null of %.5f (z %.2f), one "
              "family over 3, against an expected maximum of %.2f for %d candidates. So the counters, the primes, the totient, the "
              "prime-counting function, the polygonal and exponential sequences, the 28 affine counters and the digit expansions of "
              "pi, e, sqrt2 and phi are all flat as step keystreams."
              % (s["candidates"], top["tag"], top["rate"], top["null_mean"], top["z"], s["expected_max_z_iid"], s["candidates"]))

    try:
        subprocess.run(LED + ["experiment", "--id", E,
                              "--question", "Do the integer families - the printed integers, the counters, the primes, the constants - "
                                            "survive as step keystreams under the chain reading, where they have never been tested?",
                              "--method", "analysis/lane_844_step_numbers.py: %d candidate streams (n, n^2, n^3, triangular, primes, "
                                          "pi(n), phi(n), Fibonacci, 2^n/3^n/5^n/7^n, the 28 counters 1 + k n, the digit expansions of "
                                          "pi, e, sqrt2 and phi, and the printed integers cycled) each compared rune by rune with the "
                                          "observed step stream, with an iid bootstrap null drawn from the step marginal so a stream "
                                          "confined to 0..9 is not charged for the values it cannot take." % s["candidates"],
                              "--result", result, "--verdict", "pass",
                              "--artifact", "analysis/lane_844_step_numbers.py",
                              "--artifact", "analysis/lane_844_step_numbers.json", "--lane", "844"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E)

    text = ("The integer families are flat as step keystreams: %d candidates, best %s at z %.2f against an expected maximum of %.2f for "
            "that many draws of nothing, one over 3." % (s["candidates"], top["tag"], top["z"], s["expected_max_z_iid"]))
    detail = ("Why this is not a repetition of E42 and E46. Those rows asked whether these integers produce the ciphertext as *symbol* "
              "keystreams, and under the chain reading a keystream of integers is a keystream of *steps*, which no symbol screen can "
              "represent - so a right integer key would have died in every earlier row without a trace (K-STAT-52, K-STAT-53). This is "
              "the first test of these families on the object the chain reading needs, and it carries `lane_843`'s measured power: a "
              "keytext-built chain plant is read at 1.0000 while both symbol instruments stay flat. What remains open is the same for "
              "every family here: a chain key with drift or with a plaintext dependence is outside a rune-by-rune comparison, and the "
              "aperiodic step-autocorrelation sweep covered periods only up to 4 000. related: K-STAT-53, K-STAT-52, K-INST-390, E42, E46.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-STAT-54", "--section", STAT, "--lane", "844",
                              "--epistemic", "established", "--text", text, "--detail", detail,
                              "--experiment", E,
                              "--evidence", "analysis/lane_844_step_numbers.py",
                              "--evidence", "analysis/lane_844_step_numbers.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-STAT-54")

    rows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E64" not in {r["id"] for r in rows}:
        rows.append({
            "id": "E64", "date": "2026-12-16", "lane": "844",
            "claims": ["K-STAT-54"], "experiments": [E],
            "statistic": "the integer families as step keystreams, compared directly with the observed step stream",
            "value": "%d candidates, best %s z %.2f against an expected maximum of %.2f, one over 3"
                     % (s["candidates"], top["tag"], top["z"], s["expected_max_z_iid"]),
            "null": "iid draws from the step marginal of the canonical text, per candidate, so a stream confined to few values is not "
                    "charged for the values it cannot take",
            "argument": "data",
            "excludes": ["the integer families of E42 and E46 as aperiodic step keystreams under the chain reading: the counters, the "
                         "primes, the totient, pi(n), Fibonacci, the 28 affine counters, the constants' digits and the printed integers"],
            "leaves": ["a chain key with drift or plaintext dependence, which a rune-by-rune comparison cannot represent",
                       "step structures with a period over 4 000, outside the autocorrelation sweep"],
            "bears_on": ["K-STAT-53", "K-STAT-52", "P14-CHAIN"],
            "next": "the clock window and the seeded generators through the same comparison, which is what is left of P14-CHAIN"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(result)


if __name__ == "__main__":
    main()
