import io
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import corpus_canonical as cc  # noqa: E402

RUNES = cc.RUNES
txt = io.open(os.path.join(ROOT, "data", "krisyotam_runes.txt"), encoding="utf-8").read()
idx = [cc.IDX[c] for c in txt if c in cc.IDX]
print("total runes in file:", len(idx))
print("canonical:", cc.CANON_RUNES)
tail = idx[cc.CANON_RUNES:]
print("tail length:", len(tail))
print("tail indices:", tail[:60], "...")
latin = "".join(RUNES[i] for i in tail)
print("tail glyphs:", latin)
# Gematria Primus transliteration: the rune order maps to letters F U TH O R C G W H N I J EO P X S T B E M L NG OE D A AE Y IA EA
GP = ["F", "U", "TH", "O", "R", "C", "G", "W", "H", "N", "I", "J", "EO", "P", "X", "S", "T", "B", "E", "M", "L",
      "NG", "OE", "D", "A", "AE", "Y", "IA", "EA"]
print("GP transliteration:", " ".join(GP[i] for i in tail[-90:]))
