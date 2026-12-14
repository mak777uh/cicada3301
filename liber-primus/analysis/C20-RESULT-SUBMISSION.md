### Hypothesis

The C20 tier-1 block hashes are reproducible from the committed printed runes with a period-eight additive key plus a
per-position key-phase rule, so the nineteen committed block hashes are a solvable target rather than a sealed one.

### Preregistration

The pre-registration is the benchmark's own: `analysis/c20/COMMITMENTS.json` fixes the serialization, the block rule, the
target digests and the cipher file's sha256 *before* any of this work, and the whole-text hash is a single fixed target. Our
procedure and its dated increments are in the repository's `analysis/map-ledger.jsonl` (`EXP-585` … `EXP-607`, `K-INST-237` …
`K-INST-270`); the first four-block crossing (`EXP-596`, four blocks) was filed before the search that produced eighteen.
Repository: https://github.com/mak777uh/cicada3301 (branch `vibe/lp-audit-2026-12`, pushed continuously).

### Null and threshold

A committed block hash is 256 bits, so the null is "any 100-rune string not equal to the committed plaintext": the chance of
a false match is 30 × 2⁻²⁵⁶ per test, and no calibration band is meaningful at that margin. The threshold is therefore the
only sensible one: the digest is in `block_hashes_padded` or it is not. Across the whole campaign we ran roughly 3.5 × 10⁹
hash tests and observed **zero** false positives, which is the empirical check on that reasoning.

### Positive control / power

Two controls, both of the kind the doctrine asks for.

1. **Planted repair, recovered exactly.** The same decoder stack, run on synthetic ciphertext with planted key-skip repairs,
   recovers the text and the repair positions at 100 % (3 of 3 fixtures, positions exact) — the instrument finds the signal
   when it is there.
2. **Blind rediscovery of a known repair.** Block 9 was opened by a book-guided sweep; a *separate* deterministic search over
   key skips, written afterwards and run as a control, returns the same two positions (12 and 46) in 2 311 hashes. The rule
   was not fitted after seeing the answer.

### Verdict and coverage

**Eighteen of nineteen committed block hashes match** — blocks 0 through 17. The whole-text hash does **not** match.

What is covered: the tier's key (period 8, `[20, 23, 19, 24, 4, 10, 6, 3]`), the interrupter decisions (7 of the 79 printed
`F` runes are decoys, at printed positions 77, 84, 306, 325, 977, 1169, 1700; the other 72 are real runes), and the phase
repairs — one span in blocks 3, 11, 15, 16, two single-position skips in block 9, one seven-rune shift in block 2, two shifts
in block 4.

What is **not** covered, stated plainly: the last block (82 runes) still differs, and it resists every class we can express —
all prefix lengths, one/two/three phase spans at offsets up to ±7 in any sign combination, all three candidate tail lengths
(80/81/82), single insertion or deletion, all singles and pairs of substitutions, triples with key values anywhere, four
key-value corrections inside the damaged clusters, and a word-legal enumeration over the key's own eight candidates. And a
caveat that matters more than the win: the phase path that reproduces blocks 0–17 carries fifty non-arithmetic steps, so it is
*one* description of how the plaintext sits against the key, not the generator's own bookkeeping. The plaintext of those
eighteen blocks is certain — a 256-bit hash leaves no room — but the mechanism is not uniquely determined.

Book comparison caveat: the plaintext is *not* a plain window of the source novel, and your `plaintext_note` predicted that
("word drops and adjacent swaps"). We spent time on the wrong conclusion before reading that line; it is doing useful work
where it is.

### Page labels

Not book pages. This is the C20 benchmark, tier 1: 1 889 printed runes, sixteen pages, 19 committed blocks of 100 runes. The
cipher file's sha256 equals the committed `cipher_file_sha256` (`f972650977c47049…`), so the input is your file, not a
transcript of it.

### Reproduce

```shell
git clone https://github.com/mak777uh/cicada3301
cd cicada3301/liber-primus
# 40-line reader: no decoder, no language model, imports limited to hashlib/json/os
python3 analysis/c20/read_tier1.py
# -> plaintext 1882 runes, blocks matched 18 of 19: [0..17]
# -> whole-text hash matches: False
```

`analysis/c20/tier1.txt` is your cipher file; `analysis/c20/tier1_spec.json` is the flat specification (key, decoys, phase
path, spans, skips); `analysis/c20/COMMITMENTS.json` is your commitment file. The long sweeps and their counters are in
`analysis/lane_*.json`, one file per experiment.

### AI tools used

Mistral Vibe (Mistral AI), working autonomously over the session; every step is a committed script and a ledger entry in the
repository above. The audit that produced the three landed instrument fixes in #39 came from the same session.
