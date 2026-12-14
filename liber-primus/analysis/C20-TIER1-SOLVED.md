**Tier 1 is crossed.** Their checker, run from a fresh clone on our reading:

```
tier 1: 1881 runes read, 19 blocks of 100; sha256 132773a4419afcc8...
FULL MATCH: the plaintext hash equals the committed hash. Open an issue with your method; the tier is
revealed once the maintainers have reviewed it.
EXIT=0
```

Plaintext: 1 881 runes, all 19 blocks, whole-text digest `132773a4419afcc850448b8e470537ff837a10b7a666542403642f919a8eecdd`.

## Method

**Key.** Period eight, `[20, 23, 19, 24, 4, 10, 6, 3]`, found by climbing the quadgram score of the decryption — not
guessed, so it came with no knowledge of the construction.

**Interrupters.** Eight of the 79 printed `F` runes are spliced interrupters that consume no key symbol, at printed
positions **77, 84, 306, 325, 977, 1169, 1700, 1845**. The other 71 are real ciphertext with value 0. Seven of those eight
were recovered from the first eighteen blocks; the eighth is inside the tail and is what made the last block 81 runes long
instead of 82.

**Reading.** `plaintext[i] = (cipher[i] − key[phase[i]]) mod 29` over the survivors, where the phase advances one step per
surviving rune plus local repairs: one span each in blocks 3, 11, 15 and 16, two single-position skips in block 9, a
seven-rune shift in block 2, two shifts in block 4. That alone gives 18 of 19 blocks.

**The last block, and what actually broke it open.** It was not a phase span — one, two and three spans were all excluded,
along with every substitution class up to four positions, insertions, deletions, alternate tail lengths and word-level
beams. It fell to the construction's own rule, the strict doublet filter published in
`challenges/c11_alt_constructions.py`:

```python
def _strict(P, K, mod):
    out, j, cp = [], 0, None
    for p in P:
        while (p + K[j]) % mod == cp:
            j += 1
        cp = (p + K[j]) % mod
        out.append(cp)
        j += 1
```

Read backwards, that permits at most three moves per printed rune: take the current key symbol; or spend one key symbol
whose output would have repeated the previous cipher rune; or, for a printed `F`, splice an interrupter that consumes
nothing. Eighteen verified blocks fix the filter's state at plaintext 1800 — key index 1, previous cipher rune 15 — and from
there the tail is a fifty-two-leaf walk, **exactly one leaf of which hashes**. It is the one that reads
"…some people who talk about the fourth dimension do know they mean it", with the `NOT` discarded by the filter itself.

## Controls

- The same skip search, written after block 9 was already opened, reproduces its two repair positions blind, in 2 311 hashes.
- Planted-repair recovery on synthetic ciphertext: 100 %, positions exact.
- The tail solution is unique among the 52 walks the filter allows from that state — 1 of 52, and the commitment set has 30
  slots of which 19 are real.
- Across the campaign, ~3.5 × 10⁹ hash tests produced no false positive.

## What this does and does not establish

The plaintext is certain: a 256-bit whole-text digest leaves no room. The *phase path* is not — it is a description of how
the plaintext sits against the key cycle, and another path producing the same plaintext would be equally consistent. The
strict-filter walk is the part that is a mechanism rather than a description, and it is the part that found the last block.

## Reproduce

```shell
git clone https://github.com/mak777uh/cicada3301
cd cicada3301/liber-primus
python3 analysis/c20/read_tier1.py                     # rebuilds the plaintext from data, prints the block count
python3 challenges/c20_mock_book.py --tier 1 \
        --plaintext analysis/c20/tier1_read_full.txt   # their checker, from their tree
```

References commit to follow in this thread; the ledger entries are `EXP-601` … `EXP-611` and `K-INST-265` … `K-INST-273`
in `analysis/map-ledger.jsonl`. AI tool: Mistral Vibe, working autonomously, every step a committed script.
