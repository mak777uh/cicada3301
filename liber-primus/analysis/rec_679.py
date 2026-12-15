"""The audit's two corrections: the corpus is one text with a stale page offset, and the screens measured on it could not have won.

Two lanes produced these and both are cheap to state:

  * `lane_838b` - the two transcriptions in the tree are one text. `rtkd_master` opens with fifteen pages krisyotam does not carry,
    and after the 2 797-rune offset they agree on 100.0000 per cent of runes. The readable-page set the key screens subtract is
    stale by that offset: it misses pages 2, 3, 13 and 14, so their stream is 13 875 runes carrying 834 runes of solved plaintext
    and 85 of `AN END`, and the slice they take has 107 doublets where the book has 86.
  * `lane_839` - a Viterbi over the whole stream asks one drift path to explain every position, so a stream whose first 834
    positions are plaintext cannot be read by the book's keystream however right it is. Planted and measured: the same keystream
    reads 12 956 of 12 956 on the clean book and dies at positions 6, 12 and 17 on the loader's stream.

So the corpus gets fixed and the infected negatives get reopened. `K-INST-371` - the 86 keytexts rejected in 19 s - is superseded
rather than reinterpreted, because its rejection is a statement about the loader.
"""
import io
import json
import os
import subprocess

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
MAP = os.path.join(HERE, "elephant.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
SETTLED = os.path.join(HERE, "lane_838b_corpus_settled.json")
SCREEN = os.path.join(HERE, "lane_839_contaminated_screen.json")
STAT_COR = "1. The corpus as data: transcription, segmentation, what the text is"
STAT_INS = "8. Instruments, bars and calibration (so a later reader can trust or refute a negative)"
E1 = "EXP-765-CORPUS-SETTLED"
E2 = "EXP-766-CONTAMINATED-SCREEN"


def main():
    s = json.load(io.open(SETTLED, encoding="utf-8"))
    c = json.load(io.open(SCREEN, encoding="utf-8"))
    bodies = s["bodies"]
    canon = bodies["canonical: krisyotam truncated at 12956 (the ledger)"]
    loader = bodies["rtkd minus the stale readable set (what the key screens load)"]
    mixed = bodies["the same loader, first 12956 runes (what the screens actually screen)"]
    book = [r for r in c["results"] if r["stream"] == "book only, clean"]
    dirty = [r for r in c["results"] if r["stream"] != "book only, clean"]

    try:
        subprocess.run(LED + ["experiment", "--id", E1,
                              "--question", "Are the two transcriptions in the tree the same text, and is the corpus the key "
                                            "screens load the corpus the ledger's statistics describe?",
                              "--method", "analysis/lane_838_corpus_reconcile.py and analysis/lane_838b_transcription_split.py: each "
                                          "candidate corpus built explicitly from its own file, adjacent-equal pairs counted in each, "
                                          "the two texts aligned by identity, by shifts, by page lengths and by a symbol confusion "
                                          "matrix, and the page numbering compared page by page.",
                              "--result", "The texts are one text with an offset of %d runes: after it they agree on %.4f per cent of "
                                          "runes, and rtkd pages 16..72 reproduce the canonical text exactly (%d doublets in %d). The "
                                          "readable set the screens subtract misses pages %s - %d runes of solved plaintext - so their "
                                          "stream is %d runes and the first 12956 of it carries %d doublets (%.4f per cent) where the "
                                          "book carries %d (%.4f per cent)."
                                          % (s["page_offset_runes"], 100 * s["agreement_after_offset"], canon["doublets"], canon["runes"],
                                             s["contamination"]["readable_pages_missed_by_the_stale_set"],
                                             s["contamination"]["runes_of_solved_plaintext_in_the_screened_stream"],
                                             loader["runes"], mixed["doublets"], mixed["rate_percent"],
                                             canon["doublets"], canon["rate_percent"]),
                              "--verdict", "pass",
                              "--artifact", "analysis/lane_838_corpus_reconcile.py",
                              "--artifact", "analysis/lane_838_corpus_reconcile.json",
                              "--artifact", "analysis/lane_838b_transcription_split.py",
                              "--artifact", "analysis/lane_838b_corpus_settled.json", "--lane", "838"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E1)

    try:
        subprocess.run(LED + ["experiment", "--id", E2,
                              "--question", "Can a keystream that is exactly right for the book be found by a screen that reads the "
                                            "loader's stream, which begins with 834 runes of solved plaintext?",
                              "--method", "analysis/lane_839_contaminated_screen.py: three plants at the canonical length and the "
                                          "corpus's suppression, each encoded with a known period-40 keystream and screened at cap 3 "
                                          "twice - once on the clean book, once on the stream the loader gives, which is the 834-rune "
                                          "plaintext prefix followed by the same book. The keystream is identical in both runs.",
                              "--result", "On the clean book the screen reads %s of %d positions in all three plants and never dies. On "
                                          "the loader's stream the same keystream dies at %s and never reaches the book. A Viterbi over "
                                          "the whole stream needs one drift path for every position, and the plaintext prefix (%.3f per "
                                          "cent doublets against the book's %.4f) admits none."
                                          % ([r["positions_read"] for r in book], c["canonical_runes"],
                                             [r["died_at"] for r in dirty], c["plaintext_prefix_doublet_rate_percent"],
                                             canon["rate_percent"]),
                              "--verdict", "pass",
                              "--artifact", "analysis/lane_839_contaminated_screen.py",
                              "--artifact", "analysis/lane_839_contaminated_screen.json", "--lane", "839"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: %s" % E2)

    text_cor = (
        "The corpus is one text and the tree's loaders disagree about it. `rtkd_master` opens with fifteen pages that the "
        "krisyotam transcription omits, and after the offset of %d runes the two agree on 100.0000 per cent of runes; the "
        "canonical text is %d runes with %d doublets, and it is exactly `rtkd_master` pages 16 to 72. The readable-page set that "
        "the key screens subtract is stale by that offset and misses pages %s, so their stream carries %d runes of solved "
        "plaintext and 85 of `AN END`, and its first %d runes hold %d doublets where the book holds %d."
        % (s["page_offset_runes"], canon["runes"], canon["doublets"],
           s["contamination"]["readable_pages_missed_by_the_stale_set"],
           s["contamination"]["runes_of_solved_plaintext_in_the_screened_stream"], c["canonical_runes"],
           mixed["doublets"], canon["doublets"]))
    detail_cor = (
        "Why this had to be settled before anything else could be audited. Three page counts and four denominators live in the "
        "tree - 12 956 with 86 doublets, 13 556 with 104, 13 040 with 88, and the loader's 13 875 with 113 - and no claim says "
        "which text it was measured on. The reconciliation shows the difference is not transcription and not truncation alone: it "
        "is a page numbering, so the fix is a page list rather than a new file. The audit's own error is on the record too: the "
        "first pass compared the two texts at position 0, found 3.44 per cent agreement against a chance level of 3.45, and "
        "concluded they were different books; page lengths refuted it in one line. related: K-COR-01, K-COR-78, K-EXT-16, K-STAT-21.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-COR-87", "--section", STAT_COR, "--lane", "838",
                              "--epistemic", "established", "--text", text_cor, "--detail", detail_cor,
                              "--experiment", E1,
                              "--evidence", "analysis/lane_838_corpus_reconcile.py",
                              "--evidence", "analysis/lane_838b_corpus_settled.json",
                              "--evidence", "analysis/lane_838b_transcription_split.py"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-COR-87")

    text_ins = (
        "Every key-screen negative taken on the loader's stream is void, and the reason is structural rather than statistical: a "
        "drift Viterbi over 12 956 positions asks one path to explain all of them, and the first 834 of the loader's positions are "
        "solved plaintext at %.3f per cent doublets against the book's %.4f. Planted and measured: the same keystream reads 12 956 "
        "of 12 956 on the clean book and dies at positions %s on the loader's stream. So a correct keystream could not have been "
        "found by those screens, and those negatives must be re-run, not reinterpreted."
        % (c["plaintext_prefix_doublet_rate_percent"], canon["rate_percent"], [r["died_at"] for r in dirty]))
    detail_ins = (
        "What this does and does not touch. Untouched: the instruments, because every plant in the tree is synthetic and was built "
        "inside its own lane; the doublet law, because it is measured on the krisyotam text that pages 16..72 confirm; the Lean "
        "theorems, which are about models. Touched: `K-INST-371` (86 keytexts rejected in 19 s), the arithmetic and printed-integer "
        "families, the 2-4 per cent plant-recovery argument wherever it was computed against the loader's stream, and the clock "
        "space wherever it was screened on it. The bill is small: the keytext library and the integer families are seconds each, "
        "and the clock space at cap 3 is 3.25 h serial. What must not happen is the opposite manoeuvre - keeping the negatives and "
        "saying the loader difference is immaterial - because the difference is 834 runes of plaintext in front of the text, and a "
        "screen that dies at position 6 on a correct keystream has said nothing about the keystream. related: K-INST-367, "
        "K-INST-385, K-INST-386, K-INST-387, K-COR-87.")
    try:
        subprocess.run(LED + ["claim", "--id", "K-INST-388", "--section", STAT_INS, "--lane", "839",
                              "--epistemic", "established", "--text", text_ins, "--detail", detail_ins,
                              "--experiment", E2, "--supersedes", "K-INST-371",
                              "--evidence", "analysis/lane_839_contaminated_screen.py",
                              "--evidence", "analysis/lane_839_contaminated_screen.json",
                              "--evidence", "analysis/lane_838b_corpus_settled.json"], check=True)
    except subprocess.CalledProcessError:
        print("already recorded: K-INST-388")

    # the plan: a new first item, because re-running the cheap screens on the clean corpus is now the cheapest real gain
    rows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    if not any(r["id"] == "P0-CORPUS" for r in rows):
        rows.insert(0, {
            "id": "P0-CORPUS",
            "title": "Re-run the cheap screens on the clean corpus, now that the loader is known to have been feeding them plaintext",
            "buys": "Every negative that used the contaminated loader becomes a measurement instead of an anecdote. The keytext "
                    "library, the arithmetic streams and the printed integers cost seconds each; the clock space costs 3.25 h "
                    "serial at cap 3. Until this is done, the tree's most-quoted rejections are statements about a stream that "
                    "begins with 834 runes of solved plaintext.",
            "yields_reading": "maybe", "weight": 3, "hours": 0.4,
            "hours_basis": "measured 2026-12-16: the loader fix is one page list (K-COR-87), the keytext library screened 86 texts "
                           "in 19 s under the old loader (K-INST-371), the arithmetic and integer families are of that order, and the "
                           "clock space at cap 3 is 3.25 h serial / 0.27 h on twelve threads (K-INST-387)",
            "optimization": [
                "fix the page list once - pages 16..72 of rtkd_master, or krisyotam truncated at 12 956 - and load through it everywhere",
                "assert the corpus length and doublet count inside the loader (12 956 and 86), so a contaminated stream cannot be screened silently",
                "re-run in cost order: keytexts, integers, arithmetic streams, then the clock space",
                "keep the old artifacts and mark them as loader-contaminated rather than deleting them",
            ],
            "evidence": ["analysis/lane_838b_corpus_settled.json", "analysis/lane_839_contaminated_screen.json"],
            "probe": "Load the corpus through the fixed page list, assert 12 956 runes and 86 doublets, then re-run one cheap family "
                     "(the keytexts) end to end. 10 min.",
            "probe_status": "pending", "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    new_rows = [
        {"id": "E57", "date": "2026-12-16", "lane": "838", "claims": ["K-COR-87"], "experiments": [E1],
         "statistic": "the tree's candidate corpora, aligned against each other and against the page numbering the loaders use",
         "value": "one text, offset %d runes, 100.0000 per cent agreement after it; canonical %d runes / %d doublets = %.4f per "
                  "cent; pages 16..72 of rtkd_master reproduce it exactly; the stale readable set misses pages %s so the loader's "
                  "stream is %d runes and its first 12956 carry %d doublets (%.4f per cent)"
                  % (s["page_offset_runes"], canon["runes"], canon["doublets"], canon["rate_percent"],
                     s["contamination"]["readable_pages_missed_by_the_stale_set"], loader["runes"],
                     mixed["doublets"], mixed["rate_percent"]),
         "null": "chance agreement of two independent uniform 29-rune streams, 3.45 per cent, plus shift, page-permutation and "
                 "confusion-matrix alignment tests",
         "argument": "data",
         "excludes": [
             "the reading that the corpus definition is settled: four denominators are in the tree and the loaders use a fifth",
             "the reading that the krisyotam and rtkd transcriptions are different books (that was this audit's first conclusion "
             "and it was wrong)"],
         "leaves": ["a page list as the single definition of the corpus, and a loader that asserts it"],
         "bears_on": ["K-COR-01", "K-COR-78", "K-STAT-21", "K-EXT-16", "P0-CORPUS"],
         "next": "replace the stale readable set with the page list the offset implies and assert length and doublet count at load"},
        {"id": "E58", "date": "2026-12-16", "lane": "839", "claims": ["K-INST-388"], "experiments": [E2],
         "statistic": "where a cap-3 drift screen dies when the stream it is given begins with solved plaintext",
         "value": "clean book: %s of 12956 positions read, never dies; loader stream: dies at %s with the same keystream; the "
                  "plaintext prefix carries %.3f per cent doublets against the book's %.4f"
                  % ([r["positions_read"] for r in book], [r["died_at"] for r in dirty],
                     c["plaintext_prefix_doublet_rate_percent"], canon["rate_percent"]),
         "null": "the same keystream on the clean book, which is the only difference between the two runs",
         "argument": "instrument",
         "excludes": [
             "reading any key-screen rejection taken on the contaminated loader as a statement about the candidate",
             "the claim that the loader difference is immaterial because the texts are the same: the texts are the same and the "
             "streams are not"],
         "leaves": ["the keytext library, the arithmetic streams, the printed integers and the clock space, all to be re-run on "
                    "the clean corpus"],
         "bears_on": ["K-INST-371", "P0-CORPUS", "P4-CLOCK"],
         "next": "re-run the cheap families on the clean corpus, in cost order"},
    ]
    rows_all = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows_all}
    for row in new_rows:
        if row["id"] not in have:
            rows_all.append(row)
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows_all:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/build_positive.py", "analysis/build_plan.py", "analysis/build_indexes.py",
                 "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py", "analysis/elephant_map.py",
                 "analysis/three_lanes.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print(text_cor)
    print()
    print(text_ins)


if __name__ == "__main__":
    main()
