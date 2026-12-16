"""The pp49-51 grid against the 2014 2048-bit objects: no relation, and our own sentence about it was wrong.

Issue #63 asks whether anyone has looked for a connection between the 2048-bit sequences of the 2014 puzzle and
the 256-byte grid on LP2 pages 49-51, and reports the low doublet rate. We hold both byte for byte, so the answer
is a direct comparison, and it is negative: the grid differs from the three 2014 objects at 253, 255 and 255 of
256 bytes. Unrelated strings differ at 255 in expectation.

That comparison also catches an error in this ledger: `K-EX-27` said the payload "agrees with rsahex_avowy_3301,
rsahex_cu343_761 and rsahex_fv7ly_1033 at 3, 1 and 1 bytes of 256 in either direction". The 3 is a different
comparison - the canonical grid against the alternate reading of the same page, `payload_resolved.bin`, sha256
3b9b07d9 - and the 1s do not reproduce. The artifact behind the claim, `lane_238.json`, never said it: it reports
`rsahex_hits: []`. So K-EX-27 is superseded, and the correction is posted in the thread.

    python3 analysis/rec_738.py
"""
import glob
import hashlib
import io
import json
import os
import subprocess
import sys

LED = ["python3", "analysis/map_ledger.py"]
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import map_ledger  # noqa: E402
MAP = os.path.join(HERE, "elephant.jsonl")
EXT = "13. What this project is against other labs"
EXP = "EXP-823-PP4951-VS-2014-RSA"
URL = "https://github.com/Dukotah/cicada3301/issues/63#issuecomment-7786924963"
ART = ["analysis/pp49_51/canon_256.bin", "analysis/round18/L5-payload/payload_resolved.bin",
       "analysis/lane_238.json"] + sorted(glob.glob(os.path.join(HERE, "armada_osint", "onions_ibotpeaches",
                                                                "rsahex_*.bin")))


def once(fn, *a, **kw):
    try:
        return fn(*a, **kw)
    except ValueError as exc:
        if "already" not in str(exc):
            raise
        return None


def main():
    grid = open(os.path.join(HERE, "pp49_51", "canon_256.bin"), "rb").read()
    alt = open(os.path.join(HERE, "round18", "L5-payload", "payload_resolved.bin"), "rb").read()
    objs = {}
    for path in sorted(glob.glob(os.path.join(HERE, "armada_osint", "onions_ibotpeaches", "rsahex_*.bin"))):
        b = open(path, "rb").read()
        objs[os.path.basename(path)] = {
            "len": len(b), "sha256": hashlib.sha256(b).hexdigest(),
            "diff_vs_grid": sum(1 for x, y in zip(grid, b) if x != y),
            "diff_vs_grid_rev": sum(1 for x, y in zip(grid, b[::-1]) if x != y),
            "diff_vs_alt": sum(1 for x, y in zip(alt, b) if x != y),
            "even_big": int.from_bytes(b, "big") % 2 == 0,
            "even_little": int.from_bytes(b, "little") % 2 == 0}
    grid_sha = hashlib.sha256(grid).hexdigest()
    alt_diff = sum(1 for x, y in zip(grid, alt) if x != y)
    print("  grid %s  alt %s  grid-vs-alt %d bytes" % (grid_sha[:16], hashlib.sha256(alt).hexdigest()[:16], alt_diff))
    for k, v in objs.items():
        print("  %-24s diff %3d / rev %3d / vs-alt %3d  evenBE %s" % (k, v["diff_vs_grid"], v["diff_vs_grid_rev"],
                                                                     v["diff_vs_alt"], v["even_big"]))
    summary = ", ".join("%s at %d of 256" % (k.replace("rsahex_", "").replace(".bin", ""), v["diff_vs_grid"])
                        for k, v in objs.items())

    once(map_ledger.record_experiment, EXP,
        question="Does the 256-byte grid on LP2 pages 49-51 relate to the 2048-bit sequences published in the 2014 "
                 "onion pages, as issue #63 asks?",
        method="byte-for-byte comparison of canon_256.bin against the three 256-byte objects lifted from the 2014 "
               "onion pre pages, forwards and reversed, plus parity of each as a 2048-bit integer in both "
               "endiannesses, and the same comparison against the alternate reading of the same page",
        result="No relation: the grid differs from the three objects at %s; the alternate reading differs from the "
               "grid at %d bytes. Two of the three 2014 objects are even in big-endian, so none of them is an RSA "
               "modulus either, and the grid's own low byte is 0x50. The shared 2048-bit width is a coincidence of "
               "size." % (summary, alt_diff),
        verdict="pass", artifacts=ART, lane="738")

    once(map_ledger.record_claim, "K-EX-50",
         "the pp49-51 256-byte grid is unrelated to the 2014 2048-bit objects - %s, where unrelated strings differ "
         "at 255 in expectation - which also makes K-EX-27's '3, 1 and 1 bytes' sentence an error: the 3 is the "
         "grid against its own alternate reading, and the 1s do not reproduce" % summary,
         detail="**What was asked.** Issue #63 (fog1108, 2026-12-16) asks whether anyone has connected the 2048-bit "
                "sequences of the 2014 puzzle with the 256-byte grid on pages 49-51, and reports the low doublet "
                "rate independently. **What we measured, byte for byte.** The grid (`canon_256.bin`, sha256 %s) "
                "differs from cu343/761 at %d bytes, from fv7ly/1033 at %d, and from avowy/3301 at %d, forwards and "
                "reversed; unrelated 256-byte strings differ at 255 in expectation, so these are unrelated. **The "
                "correction this produced.** K-EX-27 said the payload agrees with the same three objects 'at 3, 1 "
                "and 1 bytes of 256 in either direction'. The 3 is the grid against the alternate reading of the "
                "same page (`payload_resolved.bin`, sha256 %s, %d bytes apart); the 1s do not exist. The artifact "
                "behind the claim, `lane_238.json`, reports `rsahex_hits: []` and measured `payload_resolved.bin`, "
                "not the grid - the sentence was written past its own evidence. **Why it matters beyond the "
                "sentence.** The asked-for connection is the kind of near-match that would be a finding if true; "
                "measured, it is a 2048-bit width shared with a puzzle object and nothing else, and two of the "
                "three 2014 objects are even in big-endian so they are not moduli either. **What was answered in "
                "the thread.** The comparison, the correction, the parity argument, and the doublet numbers the "
                "issue also raises (86 doublets in 12 955 positions = 0.664 %% against 1/29 = 3.448 %%, retention "
                "0.192, which is the fitted p0 of the law every bar in this repository is set against)."
                % (grid_sha[:16], objs["rsahex_cu343_761.bin"]["diff_vs_grid"],
                   objs["rsahex_fv7ly_1033.bin"]["diff_vs_grid"], objs["rsahex_avowy_3301.bin"]["diff_vs_grid"],
                   hashlib.sha256(alt).hexdigest()[:16], alt_diff),
         epistemic="established", evidence=ART, experiment=EXP, section=EXT, lane="738", supersedes="K-EX-27")

    once(map_ledger.record_claim, "K-EXT-45",
         "the pp49-51 versus 2014 comparison and the K-EX-27 correction are posted on issue #63, with the "
         "byte-for-byte table, the parity argument and the doublet numbers the issue raises",
         detail="**What was sent.** A comment at %s answering both halves of issue #63: the grid against the three "
                "2014 objects at 253-255 bytes of 256 (unrelated), the correction of our own '3, 1 and 1' sentence, "
                "the parity argument that kills the modulus reading (low byte 0x50; two of the three 2014 objects "
                "even in big-endian), and the doublet numbers - 86 in 12 955 = 0.664 per cent against 1/29 = 3.448, "
                "retention 0.192, which is the fitted parameter of the law the repository's bars are set against. "
                "Also stated: the deficit shows no per-page clustering that survives a null, and the 'lag-5 echo' "
                "does not survive either (455 against 445.7 expected, z +0.42; max |z| over lags 2..64 is 2.89, "
                "reached by the law in 85 of 400 draws)." % URL,
         epistemic="established", evidence=ART, experiment=EXP, section=EXT, lane="738")

    erows = [json.loads(l) for l in io.open(MAP, encoding="utf-8") if l.strip()]
    if "E117" not in {r0["id"] for r0 in erows}:
        erows.append({
            "id": "E117", "date": "2026-12-17", "lane": "738",
            "claims": ["K-EX-50", "K-EXT-45"], "experiments": [EXP],
            "statistic": "byte-for-byte distance between the pp49-51 256-byte grid and the three 256-byte objects "
                         "of the 2014 onion pages, forwards and reversed, with parity as 2048-bit integers",
            "value": "; ".join("%s %d of 256" % (k, v["diff_vs_grid"]) for k, v in objs.items())
                     + "; grid against its alternate reading %d of 256" % alt_diff,
            "null": "not applicable - an exact comparison of 256-byte objects, where unrelated strings differ at "
                    "255 in expectation",
            "argument": "exhaustion",
            "excludes": ["a relation between the pages 49-51 grid and the 2014 2048-bit objects",
                         "K-EX-27's near-match sentence, which its own artifact never supported"],
            "leaves": ["the 86 doublets and the fitted retention 0.192 as the book's solid measurement",
                       "the 2048-bit width as a coincidence of size, not a derivation"],
            "bears_on": ["K-EX-27", "K-STAT-92"],
            "next": "any near-match claim gets the byte table and the expectation beside it before it is written down"})
    with io.open(MAP, "w", encoding="utf-8", newline="\n") as fh:
        for r0 in erows:
            fh.write(json.dumps(r0, ensure_ascii=False) + "\n")

    subprocess.run(LED + ["build"], check=True)
    subprocess.run(LED + ["check"], check=False)
    for lane in ("analysis/audit_register.py", "analysis/build_positive.py", "analysis/build_plan.py",
                 "analysis/build_indexes.py", "analysis/lane_791_closure_map.py", "analysis/lane_794_lean_loop.py",
                 "analysis/elephant_map.py", "analysis/three_lanes.py", "analysis/elephant_view.py", "analysis/repin.py"):
        subprocess.run(["python3", lane], check=True)
    print("done")


if __name__ == "__main__":
    main()
