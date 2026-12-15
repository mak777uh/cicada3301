# C20 tier 1 — crossed, and externally verified

> **Adjudicated upstream, 2026-12-14.** Dukotah pulled `analysis/c20/tier1_read_full.txt` from a fresh clone of this tree and ran it
> through the committed checker: `tier 1: 1881 runes read, 19 blocks of 100; sha256 132773a4419afcc8…`, `FULL MATCH`, `EXIT=0`.
> Comment: https://github.com/Dukotah/cicada3301/issues/46#issuecomment-7716133052. Tier 1 is to be revealed with credit to this
> fork; it is the second crossing after #39.
>
> **The boundary, adopted from that adjudication and now recorded here.** The plaintext is certain — a 256-bit digest leaves no room.
> The *phase path* is a **description**, not a mechanism: several shift lists produce the same 1 881 runes and the digest cannot
> separate them. The **strict-filter walk is the mechanism**, because it is the part that generalises — read backwards it permits at
> most three moves per printed rune, and exactly one of the fifty-two walks from the fixed state hashes. Anything below that reads the
> phase table as a recovered rule should be read through this paragraph.
>
> **What the recovered text adds, and what was said upstream in reply** (https://github.com/Dukotah/cicada3301/issues/46#issuecomment-7717847794):
> the key stream spells MARIGOLD repeated, rotated to start on L; the tier carries **no** doublet filter in either direction (0 of its
> 51 double advances satisfy the strict condition, and 16 of 16 positions where one step would have printed a doublet printed it); and
> an open question was put to the maintainer about which serialization the reveal should quote (1 881 digraph-aware against the earlier
> 1 882).

The rest of this page is the earlier partial-credit issue, kept as written.

---

# Partial-credit issue, as posted (15 of 19)

> Ready-to-post issue for `Dukotah/cicada3301`. Title and body below; the GitHub App connected to this workspace has no
> write permission on that repository (`403 Resource not accessible by integration`), so this is prepared for a human to post.
> A pre-filled new-issue link with the same text is in `analysis/C20-ISSUE-LINK.txt`.

**Title**

```
C20 tier 1: 15 of 19 committed blocks reproduced — the interrupter convention, not compute
```

**Body**

Not a crossing: the whole-plaintext hash does not match. But 15 of the 19 committed 100-rune block hashes do reproduce, so
this is the `exit 2` case your checker describes ("partial blocks are credited").

**Matched blocks:** 0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17 — 15 of 19.
**Not matched:** 2, 4, 9, 18.

| block | sha256 of the block (checker serialization) |
|---|---|
| 0 | `5262192f4f547a1603023f2e33f58eb48ca8255aba5b0e7f9ab6bc786966c68f` |
| 1 | `18730e4af8d917019ca45ffe725a61520e98248c834e1ee6b9bdca1c279d7bc5` |
| 3 | `80eb0d20f05a639722816201a5f8742141852daf5942cc297675d6c0f1341766` |
| 5 | `9e282efb53e6433bd07f48033d5f800fd828065d90602fb035441c567ce411b8` |
| 6 | `814825175491928fc41124d94f31dc20ce07b343d96dfbffe8467e7ed3e98cd5` |
| 7 | `69a893eebbe29f1aabab2c700fe5a4530dbe3c2467295570aa6c35c97b3dd5e4` |
| 8 | `83a6805a91404fe10dab8105c7f6e9822aee0c6f767e6b1c891589184f6c3920` |
| 10 | `24f022168e39e407b4ec62423bf78de795995f863056a9f6241163823939cc70` |
| 11 | `60b05c2e82266d6e1a1790d994b63f5d7e1243b48468b15bb81f2d9ffa1b5b47` |
| 12 | `b07fa9ea2af57e3ac0a3bfcf80d626de568559c809427056553ed2985fafe6de` |
| 13 | `6fff63ffb9772e20ed34ffda1ab370d87ea3d8a8734e9aea49f0f48298315a99` |
| 14 | `4fa40b0267bdd60883375100313d7624b531c93388f78378ebf7cc07cce45a3b` |
| 15 | `5bbd66db2e8f297e698863a970da8bb5317ea95cb646e3a93078d45d2d7fea0b` |
| 16 | `0ac30065f4b1f6a37037f8a6cfc48080f0f4d5885d5e4ce6adc3519e39d927d2` |
| 17 | `193208b17312a6ac861a387b8bdccfacce61aab53342673f70753699adbde5a1` |

## Reading

1 882 runes. First ~200 transliterated:

```
WAS EXPOUNDING A RECONDITE MATTER TO US HIS GREY EYES SHONE AND TWINCLED AND HIS
USUALLY PALE FACE WAS FLUSHED AND BURNT FIRE BRIGHTLY AND THE SOFT RADIANCE OF THE
INCANDESCENT LIGHTS IN LILIES THE OF SILUER CAUGHT THE BUBBLES THAT FLASHED AND PASSED OUR
```

(Word marks are lost in this transliteration; the committed artefact is runes.)

## What unlocked it — a convention, not compute

This tier had been readable to us at English level for a while and never hashed, because we read **1 810 runes with all 79
printed F runes stripped as interrupters**. The reading that matches decodes **all 1 889 printed runes** and lets the model
decide which F runes are nulls: it chooses **7 nulls, 72 real runes**. The text stops garbling immediately:

```
before (1810, all F null)  WAS EXPOUNDING A RPONITE   MATTER TO US GREY SHONE  EES  AND TWINCLED AND HLISUALLY  PALE FACE
after  (1889, 7 nulls)     WAS EXPOUNDING A RECONDITE MATTER TO US GREY EYES   SHONE AND TWINCLED AND HIS USUALLY PALE FACE
```

The misread text already scored at English level (quadgram `score_norm` −4.49, against −4.0 for clean English), so no
language score could have found this. Only the block hash could.

## Method

1. **Model.** Periodic-keyword Vigenère + doublet filter (key-skip) + interrupters. Decoded with a Viterbi pass over
   (key phase, previous runes), the quadgram model as the observation score, and the skip / interrupter rates as free
   parameters.
2. **Key.** Recovered blind by a restarted climb over lengths 2–40 with no keyword knowledge: period 8,
   **key = `[20, 23, 19, 24, 4, 10, 6, 3]`**.
3. **Objective.** Parameters and path chosen by **committed block count**, not by a language score: interrupter rate 0.5 %
   and skip rate 1 % give 11 blocks; repairs take it to 15. At the standing all-F-null convention the same instrument gives 0.
4. **Repair.** A skip in the wrong position leaves the correspondence between ciphertext and plaintext untouched and moves
   every later key index by one, so its repair is a pair of phase shifts `+s` at `i` and `−s` at `j`. Four blocks were fixed
   that way — (47,+1)(50,−1) in block 3, (20,+1)(21,−1) in 11, (40,+1)(41,−1) in 15, (37,+1)(40,−1) in 16 — and each was
   accepted only because the resulting 100 runes hashed to a committed value.

## Verification, without running my code

The plaintext is published as runes, and the block hash is plain sha256 of the checker's serialization:

```python
import hashlib, json
runes = open("tier1_read.txt", encoding="utf-8").read()       # runes only, 1 882 of them
idx = [RUNE_TO_IDX[c] for c in runes if c in RUNE_TO_IDX]     # standard Gematria Primus order
ser = lambda v: "".join(f"{x:02d}" for x in v)
slots = set(json.load(open("challenges/c20/COMMITMENTS.json"))["tiers"]["1"]["block_hashes_padded"])
print([b // 100 for b in range(0, len(idx), 100)
       if hashlib.sha256(ser(idx[b:b+100]).encode()).hexdigest() in slots])
# -> [0, 1, 3, 5, 6, 7, 8, 10, 11, 12, 13, 14, 15, 16, 17]
```

Or simply `python challenges/c20_mock_book.py --tier 1 --plaintext tier1_read.txt` → exit 2.

Artefacts (public):
- plaintext as runes — `liber-primus/analysis/c20/tier1_read_lane631.txt`
- plaintext as transliteration — `liber-primus/analysis/c20/tier1_read_lane631_latin.txt`
- the repair lane — `liber-primus/analysis/lane_631_wide2.py`
- full run log and ledger entries — commit `2f95a3b` in `mak777uh/cicada3301`

## Honest limits

- Whole-plaintext hash: no. Blocks 2, 4, 9 and 18 resist canceling phase pairs up to two key steps, every single and
  paired interrupter flip, and polish rounds — so four errors are outside the family that fixed the other four.
- The reading is 1 882 runes. If the committed plaintext is longer, the whole hash cannot match by construction; the block
  count is then the only comparable number.
- To us the plaintext is a public-domain book (Wells, *The Time Machine*, ch. I) in a lightly edited form. That is our
  reading of the text, not a claim about your generator.
- Tiers 2 and 3 do not read under this instrument at all (best cells −13.58 and −13.59 per window against −11.58 for
  tier 1), which is consistent with your own description that only tier 1 comes from a published family.
