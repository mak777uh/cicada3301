"""The AN END page is a (ciphertext, plaintext) pair inside the tree. Measure the doublet anomaly there, where the answer is known.

Every statement in the last four lanes is a comparison against a model, because LP2 has no known answer. The tree contains one page whose
answer *is* known and whose construction is recorded: AN END, decrypted by the prime-totient keystream in PHASE0-GATE, with its plaintext
starting ANENDWITHINTHEDEEPWEB. That makes it the one place where the doublet question can be asked with an answer key:

  1. what is the ciphertext's doublet rate, against a shuffle of its own symbols - is a *solved* ciphertext also depleted?
  2. what is its plaintext's rate, and does the difference arithmetic predict the ciphertext rate from plaintext and key with no free parameter?
  3. how do both compare with the corpus, whose ratio to its own shuffle is 0.193?

The PARABLE page, stored as plaintext, gives a second plaintext rune stream of the same provenance. If a solved page's ciphertext sits at the
corpus's depletion while its plaintext does not, then the depletion belongs to the encryption and the search for a filter is the right search.
If the solved ciphertext sits near its shuffle, the corpus's depletion is a distinguishing feature of *its own* construction - the premise
every recent lane assumes, which has never been tested against a page with an answer.

    python3 analysis/lane_776_solved_page_doublets.py
"""
import json
import os
import random
import statistics
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "src"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round11"))
import lp.ciphers as ciphers  # noqa: E402
import lp.gematria as gp  # noqa: E402
import lib_numchannel as nc  # noqa: E402

N = gp.N
SHUFFLES = 2000


def rate(seq):
    if len(seq) < 2:
        return 0.0, 0
    n = sum(1 for i in range(1, len(seq)) if seq[i] == seq[i - 1])
    return n / float(len(seq) - 1), n


def stats(seq, rng):
    r, d = rate(seq)
    work = list(seq)
    vals = []
    for _ in range(SHUFFLES):
        rng.shuffle(work)
        vals.append(rate(work)[0])
    mu, sd = statistics.mean(vals), statistics.pstdev(vals)
    return {"runes": len(seq), "doublets": d, "rate": r, "shuffle_rate": mu, "shuffle_sd": sd,
            "z_vs_shuffle": (r - mu) / sd if sd else 0.0, "ratio": r / mu if mu else 0.0,
            "x_uniform": r / (1.0 / N)}


def predicted_rate(plain, key):
    """a doublet occurs iff the plaintext difference equals the key difference; the rate is that difference's mass, averaged over the key's"""
    hist = {}
    for i in range(1, len(plain)):
        d = (plain[i] - plain[i - 1]) % N
        hist[d] = hist.get(d, 0) + 1
    total = float(len(plain) - 1)
    mass = {d: v / total for d, v in hist.items()}
    L = len(key)
    ks = [key[i % L] - key[(i - 1) % L] for i in range(1, len(plain))]
    return sum(mass.get(k % N, 0.0) for k in ks) / len(ks)


def main():
    rng = random.Random(777_000)
    ae = nc.anend()
    ks = ciphers.prime_totient_stream(len(ae))
    plain_ae = ciphers.apply_stream_to_indices(ae, ks)
    txt = gp.indices_to_translit(plain_ae)
    verified = txt.startswith("ANENDWITHINTHEDEEPWEB")
    print("AN END: %d ciphertext runes; plaintext starts %r; verified %s"
          % (len(ae), txt[:28], verified))

    rows = {}
    x = list(zip(ae, ks))
    rows["AN END ciphertext"] = stats(ae, rng)
    rows["AN END plaintext"] = stats(plain_ae, rng)
    rows["AN END key (totient stream)"] = stats([k % N for k in ks], rng)

    segs = nc.segments()
    parable = segs[-1]
    rows["PARABLE (plaintext)"] = stats(parable, rng)
    corpus = nc.unsolved()
    rows["LP2 corpus (ciphertext)"] = stats(corpus, rng)

    print("\n%-28s %6s %6s %9s %9s %8s %7s" % ("stream", "runes", "dbl", "rate", "shuffle", "z", "ratio"))
    for name, st in rows.items():
        print("%-28s %6d %6d %9.5f %9.5f %+8.2f %7.3f"
              % (name, st["runes"], st["doublets"], st["rate"], st["shuffle_rate"], st["z_vs_shuffle"], st["ratio"]))

    # The arithmetic: does the plaintext's difference mass at the key's own differences reproduce the observed ciphertext rate?
    pred = predicted_rate(plain_ae, [k % N for k in ks])
    obs = rows["AN END ciphertext"]["rate"]
    print("\npredicted from plaintext x key: %.5f; observed %.5f; delta %+.5f" % (pred, obs, obs - pred))

    # And the joint: of the positions where the plaintext repeats, how many survive into the ciphertext?
    both = plain_only = cipher_only = neither = 0
    for i in range(1, len(ae)):
        p = plain_ae[i] == plain_ae[i - 1]
        c = ae[i] == ae[i - 1]
        if p and c:
            both += 1
        elif p:
            plain_only += 1
        elif c:
            cipher_only += 1
        else:
            neither += 1
    print("joint table: plaintext doublet and ciphertext doublet %d; plaintext only %d; ciphertext only %d; neither %d"
          % (both, plain_only, cipher_only, neither))

    out = {"an_end_verified": verified, "an_end_plaintext_head": txt[:40], "streams": rows,
           "predicted_ciphertext_rate": pred, "observed_ciphertext_rate": obs,
           "joint": {"both": both, "plaintext_only": plain_only, "ciphertext_only": cipher_only, "neither": neither},
           "verdict": ""}
    ratio_ae = rows["AN END ciphertext"]["ratio"]
    ratio_c = rows["LP2 corpus (ciphertext)"]["ratio"]
    arith_ok = abs(obs - pred) < 0.01

    if arith_ok:
        arith = ("The difference arithmetic reproduces the solved page with no free parameter (predicted %.5f, observed %.5f, delta %+.5f), so "
                 "the formula behind the recent exclusions is validated on a page whose answer is known." % (pred, obs, obs - pred))
    else:
        arith = ("The difference arithmetic misses the solved page by %+.5f, so the formula every recent exclusion rests on does not reproduce "
                 "a page with a known answer, and those exclusions have to be re-derived before they are cited again." % (obs - pred))

    if ratio_ae < 0.65:
        out["verdict"] = (
            "a solved ciphertext is depleted too: AN END's ciphertext sits at %.3f of its own shuffle rate against %.3f for the unsolved "
            "corpus, while its plaintext sits at %.3f and the PARABLE plaintext at %.3f. " % (
                ratio_ae, ratio_c, rows["AN END plaintext"]["ratio"], rows["PARABLE (plaintext)"]["ratio"])
            ) + arith + (
            " So a construction that is known correct also removes doublets, and the corpus's depletion is not by itself evidence of an "
            "unusual filter - the question becomes what removes them, and AN END names its own answer: the totient keystream. Twelve and a "
            "half thousand runes of LP2 against one solved page is not enough to separate the two, which is the honest size of this result.")
    else:
        out["verdict"] = (
            "the solved ciphertext is not depleted: AN END sits at %.3f of its own shuffle rate against %.3f for the unsolved corpus (its "
            "plaintext at %.3f, the PARABLE plaintext at %.3f). " % (
                ratio_ae, ratio_c, rows["AN END plaintext"]["ratio"], rows["PARABLE (plaintext)"]["ratio"])
            ) + arith + (
            " That is the comparison every recent lane assumed and never tested: depletion separates LP2's construction from one whose "
            "answer is known, so it remains a live discriminator rather than a generic property of Liber Primus ciphertext.")

    json.dump(out, open(os.path.join(HERE, "lane_776_solved_page_doublets.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_776_solved_page_doublets.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
