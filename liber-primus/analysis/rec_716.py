"""The three rune counts reconcile to the rune, and the "missing page 55" is a numbering artefact - including one I invented myself.

The external sheet lists the 12 956 / 13 039 / 15 933 disagreement as unresolved, and this tree has carried it the same way. `lane_885` closes it by
arithmetic on the two lineages we hold:

  * **12 956** - the 55 unsolved pages we pin;
  * **13 041** - those plus the AN END page at **85** runes, and **13 039** is the same plus AN END at **83**, which is what another transcription gives
    the page, so the two conventions differ by the length of one page and nothing else;
  * **13 136** - the krisyotam lineage's whole total: 12 956 + 85 + 95 (PARABLE);
  * **15 933** - the rtkd master: 2 797 runes of fifteen LP1 pages **plus** 13 136, with one empty page.

The mapping is exact: the master's unsolved pages 15..70 correspond one-to-one to our 55 pages, its page 65 is empty, and pages 71 and 72 are AN END and
PARABLE. So no unsolved page of that lineage is missing from the pin.

The mistake worth keeping: `relikd_p54-55.txt` holds 308 runes, its last 76 are our page 54, and the 232 before them looked like a page nobody counts.
They are our page 53. relikd's numbering runs one higher than the pin's in the tail, and I formed the missing-page hypothesis in the middle of this pass
before checking it. That is the same failure the ledger keeps guarding against, caught this time by an exact-match test instead of by a reader.

    python3 analysis/rec_716.py
"""
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
REG = os.path.join(HERE, "audit-register.jsonl")
PLAN = os.path.join(HERE, "plan-by-impact.jsonl")
MAP = os.path.join(HERE, "elephant.jsonl")
COR = "5. The corpus, its transcription and the line between what was seen and what was inferred"
EXP = "EXP-799-CONVENTIONS-RECONCILED"
ART = ["analysis/lane_885_conventions.py", "analysis/lane_885_conventions.json", "analysis/reference-audit.json"]


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    d = json.load(io.open(os.path.join(HERE, "lane_885_conventions.json"), encoding="utf-8"))
    a, mp, rk = d["checks"]["arithmetic"], d["checks"]["page_map"], d["checks"]["relikd_p54_55"]

    once(
        map_ledger.record_experiment, EXP,
        question="Do the three rune counts in circulation - 12 956, 13 039 and 15 933 - describe different texts, or the same text counted three ways?",
        method="exact-content mapping of the pin's 55 pages onto the rtkd master's 73, then the arithmetic of each published total against the page "
               "lengths the two lineages actually hold, plus a check of the file that looked like an uncounted page",
        result="One text, counted three ways. %d unsolved + %d (AN END) = %d, and 13 039 is that with AN END at 83; + %d (PARABLE) = %d, the krisyotam "
               "lineage's whole total; %d (fifteen LP1 pages) + %d = %d, the master. The map is exact: our pages correspond to master pages 15..70 with "
               "master page 65 empty. relikd_p54-55.txt's 308 runes are our pages %s and %s, so the 'uncounted 232' is our page 53 and the numbering "
               "there runs one higher than the pin's."
               % (a["unsolved"], a["an_end_len"], a["unsolved_plus_an_end"], a["parable_len"], a["krisyotam_lineage_total"], a["lp1_prefix"],
                  a["krisyotam_lineage_total"], a["rtkd_master_total"], rk["first_232_is_pin_page"], rk["last_76_is_pin_page"]),
        verdict="pass",
        artifacts=ART,
        lane="885")

    once(map_ledger.record_claim, "K-COR-92",
         "The three rune counts are one text counted three ways and reconcile to the rune: 12 956 unsolved, 13 041 with AN END at 85 (13 039 with it "
         "at 83), 13 136 with AN END and PARABLE, 15 933 with the fifteen LP1 pages added",
         detail="The ledger has carried '12 956 / 13 039 / 15 933' as an open convention problem. It is not a disagreement about the text. Mapping the "
                "pin's pages onto the rtkd master by exact content gives a one-to-one correspondence over master pages 15..70, with master page 65 "
                "empty, and then the totals add up: **%d** unsolved; **%d** with AN END (**85** runes here, **83** in the convention that gives 13 039, "
                "so that difference is one page's length and nothing else); **%d** with AN END and PARABLE (**95**); and **%d** = **%d** of fifteen LP1 "
                "pages plus the %d. Both reconstructions are exact, not approximate. What this settles: the pin counts the unsolved pages and only those, "
                "so every statistic in the ledger is a statement about 55 of the book's 57 rune-bearing pages after the cover; nothing in the corpus was "
                "silently missing. What it does not settle: why AN END prints 85 runes in one transcription and 83 in another - two runes, priced as "
                "P35, and the same ambiguity that makes the F convention undecidable in lane_884."
                % (a["unsolved"], a["unsolved_plus_an_end"], a["krisyotam_lineage_total"], a["rtkd_master_total"], a["lp1_prefix"],
                   a["krisyotam_lineage_total"]),
         epistemic="established",
         evidence=ART,
         experiment=EXP, section=COR, lane="885")

    rows = [json.loads(l) for l in io.open(REG, encoding="utf-8") if l.strip()]
    have = {r["id"] for r in rows}
    new = [
        ("A9-11", "a full unsolved LP2 page of 232 runes is held in data/sources and outside the pin",
         "**refuted, by my own check**",
         "the 232 runes before our page 54 in relikd_p54-55.txt are our page 53: both halves match pin pages exactly, and relikd's numbering runs one "
         "higher than the pin's in the tail. The master's unsolved pages map one-to-one onto the pin's 55 with page 65 empty",
         "the hypothesis was formed in this pass and killed in the same pass; it is recorded because a reader who takes a file name at face value will "
         "form it again", "closed"),
        ("A9-12", "12 956, 13 039 and 15 933 are three different conventions that cannot be reconciled",
         "**wrong - they reconcile to the rune**",
         "K-COR-92 and lane_885: 12 956 + 85 = 13 041, and 13 039 is that with AN END at 83; + 95 = 13 136; 15 933 = 2 797 (fifteen LP1 pages) + 13 136",
         "the pin's scope is now stated in one line: the unsolved pages and nothing else. What remains open is the length of AN END, 83 or 85, which is "
         "P35", "closed"),
        ("A9-13", "a transcription's page numbers can be carried across lineages without adjustment",
         "**wrong**", "relikd's p54-55 is the pin's pages 53-54, and the rtkd master is offset by fifteen pages at the front; a file name is not a key to "
         "a page number", "any future comparison must map by content, as lane_885 does, not by name", "closed"),
        ("A9-14", "the F convention question was untouched by the community",
         "**wrong - there is prior art, including a beam**", "upstream issue #21 (C11) names ledger row R48-M1-C11-ALT-CONSTRUCTION-BASELINE and ships "
         "c11_beam_hidden_f_rev2.py with F interrupters and a soft filter; dbourdeau #1753 gives a page-55 boundary at p = 129 where only m = 9, 12 "
         "and 21 pass with an ordinary F and none with a literal F",
         "lane_884 must be re-run from that prior art instead of from scratch; recorded as the reason the open question is worth reopening rather than "
         "re-deriving", "open"),
        ("A9-15", "mariostabile1/cicada3301 is an independent laboratory whose agreement supports our verdict",
         "**no - it is a verbatim mirror**", "identical title, identical OTP-class verdict, identical 12 956 over pages 0-54: it is a copy of this "
         "project's upstream, not a second measurement of the same object",
         "phantom corroboration is how a field convinces itself; the reference audit now marks mirrors as mirrors", "closed"),
        ("A9-16", "the paste's list of open questions is a list of things nobody knows",
         "**partly**", "one of its white spots is filled here (the transcription diff, lane_278/lane_838b), one is closed upstream (the 2014 "
         "steganography toolchain, FlareZ123 #463), one is not a white spot but a numbering artefact (page 55), and the homogeneity test it says was "
         "never run exists as our per-page dispersion measurement, chi-square 58.9 on 54 df, z 0.47, which is underpowered rather than absent",
         "P32, P33 and P35 are the three items that survive the sheet's own list as work", "closed"),
    ]
    for rid, claim, verdict, ev, act, state in new:
        if rid in have:
            continue
        rows.append({"id": rid, "audit": "A9", "audit_date": "2026-12-17",
                     "source": "twelfth pass, the reference sheet's convention problem closed and its prior art found",
                     "claim": claim, "verdict": verdict, "evidence": ev, "action": act, "state": state})
    with io.open(REG, "w", encoding="utf-8", newline="\n") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    prows = [json.loads(l) for l in io.open(PLAN, encoding="utf-8") if l.strip()]
    if "P35-ANEND-LENGTH" not in {r["id"] for r in prows}:
        prows.append({
            "id": "P35-ANEND-LENGTH",
            "title": "Settle the AN END page at 83 or 85 runes, the two runes that make 13 039 and 13 041 two conventions",
            "buys": "The convention problem in the ledger collapses to one page's length: 13 039 = 12 956 + 83 and 13 041 = 12 956 + 85, and the page is "
                    "85 runes in the rtkd and relikd lineages we hold. Two runes decide it, and those two runes are almost certainly the ambiguous pair that "
                    "`lane_263` already met - the same ior/ear ambiguity, and the same one that makes the F convention undecidable. Settling it fixes the "
                    "length of the page that every totient-class exclusion rests on, and it tells us whether 13 039 is 'our 12 956 plus a page transcribed "
                    "elsewhere' rather than a different corpus.",
            "yields_reading": "no",
            "weight": 2,
            "hours": 1.0,
            "hours_basis": "compare the three transcriptions of AN END rune by rune against the page image description, decide the two positions, and "
                           "restate the totals in the ledger; no search",
            "optimization": [
                "start from lane_263, which already isolates one mismatch at the ior/ear position",
                "do not re-derive the totient alignment; take the established one",
                "the answer is a decision about two runes, so record it as a claim with the alternative kept visible",
            ],
            "evidence": ["analysis/lane_885_conventions.json", "analysis/lane_263_anend_std.py", "analysis/lane_884_anend_f_escape.json"],
            "probe": "diff the AN END transcriptions of relikd and the master and report how many positions differ at all; if more than five, the item is "
                     "a transcription project and not an hour. 20 minutes.",
            "probe_status": "pending",
            "probe_outcome": None})
    with io.open(PLAN, "w", encoding="utf-8", newline="\n") as fh:
        for r in prows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E99" not in {r["id"] for r in erows}:
        erows.append({
            "id": "E99", "date": "2026-12-17", "lane": "885",
            "claims": ["K-COR-92"], "experiments": [EXP],
            "statistic": "exact-content page mapping between the pinned corpus and the rtkd master, plus the arithmetic of every published rune total "
                         "against the page lengths both lineages hold",
            "value": "12 956 (55 unsolved) + 85 (AN END) = 13 041 and 13 039 with AN END at 83; + 95 (PARABLE) = 13 136; 2 797 (fifteen LP1 pages) + "
                     "13 136 = 15 933. Both reconstructions exact",
            "null": "not a probability statement: the mapping is by exact page content, so a wrong correspondence cannot pass",
            "argument": "bookkeeping",
            "excludes": ["the reading of 12 956 / 13 039 / 15 933 as three different corpora",
                         "the hypothesis that an unsolved page is held outside the pin - the 232 uncounted runes are page 53"],
            "leaves": ["whether AN END prints 83 or 85 runes, which is the whole of the remaining difference (P35)",
                       "the F convention, for which upstream has prior art that must be read first (issue #21, dbourdeau #1753)"],
            "bears_on": ["K-COR-35", "K-COR-36", "K-STAT-83"],
            "next": "P35 is an hour and it closes the last piece of the convention question: two runes on one page"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r in erows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
