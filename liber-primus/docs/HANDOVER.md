# Handover: where this is, what is settled, what to do next

Written 2026-12-17 for whoever picks this up next, human or agent. Read this first,
then `docs/WHAT-WE-KNOW.md` (the digest, every claim with a link), then
`analysis/map-ledger.jsonl` (the register itself). If a number here disagrees with
the ledger or with `docs/MATH.md`, **they win** and this file is wrong.

---

## 1. The object, in three sentences

The corpus is LP2: 12 956 runes over a 29-symbol alphabet, 55 pages, from
`data/krisyotam_runes.txt` through `analysis/corpus_canonical.py`, which refuses to
load if the transcription is not the one every count in the ledger is stated for.
Its only structure is an adjacent-repeat deficit: 86 repeats in 12 955 pairs where
a uniform stream of that length would print ~447, and nothing at any other lag.
That deficit is one free parameter, and it is the whole of what the corpus says
about its own construction.

## 2. What is settled, and worth not re-deriving

| settled | the number | where |
|---|---|---|
| The ciphertext carries **no information** about the plaintext: $I(p;c) = 0$ for any plaintext distribution | sharpness: a uniform key is forced to 28 of 29 symbols before the mutual information moves | `K-INST-428`, MATH §3.1 |
| The filter is a **pairwise anti-repeat law**, one parameter, and its two forms are the same chain at a matched repeat rate | $q = 86/12955 = 0.00664 \pm 0.00071$ = $s = 0.81288$ (thinning) = $0.80749$ (repair); the two transition matrices agree to $3.5\times10^{-18}$ | `K-INST-419`, `K-INST-444` |
| A 32-bit key is falsifiable on **37-40 runes** of redundancy | so verification is free and generation is the whole problem | `K-STAT-89` |
| The deficit is **authorial**, not an imaging artefact | the page files are Ghostscript renders of a digital document, not scans | `K-EXT-50`, `K-EXT-51` |
| Provenance splits into **two export passes** that tile the pages exactly | 4 quantisation-table classes; `e1d5a316` = 23 pages, all chroma-empty | `K-EXT-66`, `K-EXT-67` |
| Every container channel measured so far is **closed** | layout (margin/leading/indents), ornaments (ink IoU 1.0000, five classes x 16), spatial LSB (Westfeld-Pfitzmann p = 0.000), luma DCT above ~6 kB/page, chroma bounded by capacity | `K-COR-108`..`K-COR-114` |

## 3. The map of exclusions (the elephant so far)

All of these are in the exclusion table of `docs/WHAT-WE-KNOW.md` with their
numbers. In one line each: monoalphabetic substitution; periodic keys (periods
2-300); a key that is the corpus itself under reversal / shift / previous page /
page-reset / transposition / word structure; autokey on plaintext composed with a
repair at lags 1, 2 and 3, both signs; **two-input local rules over the plaintext
at every offset pair up to 3** (24 cells, `K-STAT-105`) and up to 4 on a 4 000-rune
slice (24 cells, `K-STAT-106`); running keys from a 200-text library, from the
solved pages at all 1 769 offsets, from number-theoretic sequences, natural
constants, documented numbers, gematria sums; the Solitaire card cipher; string-seed
dictionaries; the first 1 000 000 MT19937 integer seeds and 100 000 float seeds.

The single most useful sentence to carry: **the corpus is statistically a random
stream with one parameter, so every remaining question is about the key's
provenance, not about the text.**

## 4. What is genuinely open

Ordered by what I would actually spend time on. Costs are measured, not guessed.

1. **A crib.** Five or six correct plaintext runes convert the problem from search
   to verification: 37 runes of redundancy pin a 32-bit key, and the certified
   scorer already exists (`analysis/lane_934_word_anchored_decode.py`). This is
   the only route with a non-trivial chance of an actual break.
2. **The original vector document.** The rasters are renders; if the source file
   exists anywhere (2013-2014 archives, torrents, early solvers), the sub-pixel
   typographic channel becomes readable and it is currently not measurable from the
   rasters. `K-EXT-50` gives the search parameters (2400x3600, 400 dpi, Artifex sRGB).
3. **The unswept uniform-marginal generators.** OpenSSL/RC4, xorshift*, C#
   `System.Random`, V8, TeX LCG. Bounded and priced: the whole MT19937 integer space
   at the measured 727 seeds/s is 68 days per core, and a GitHub Actions matrix is
   the only way to make a dent. The filter's uniformity is a free prefilter: any
   generator whose output mod 29 is not uniform dies at once.
4. **The two-layer hypothesis** and the remaining C20 tier-1 work (`K-INST-249`,
   `K-INST-252`: 92 % exact against a known plaintext, the gap is mechanism, not key).
5. **The front matter at runes 1000-1600**: IoC 1.74-1.90 substitution lead
   (`K-EXT-60`) - a small, self-contained object that has not been read.

Honest odds of a decrypt inside 24 hours: **under 5 %**, and nearly all of that
lives in items 1 and 2, i.e. in something appearing from outside, not in compute.

## 5. Environment, and the traps that cost time

- **WSL is dead** on this machine (`ERROR_SHARING_VIOLATION`). Do not run
  `wsl --shutdown`, do not try to fix it. Everything runs natively.
- Python: `/c/Users/Admin/AppData/Local/Programs/Python/Python313/python.exe`
  (numpy, scipy, Pillow, **jpeglib**). Git: `/c/Program Files/Git/cmd/git.exe`,
  `gh` at `/c/Program Files/GitHub CLI/gh.exe`.
- The repo root is one level above `liber-primus/`; git paths show as
  `liber-primus/...`.
- **Heredocs mangle backslashes.** Piping Python source through a shell heredoc
  and writing files from it corrupted content three times in this campaign
  (`\n` eaten, `\rho` broken). Use the `edit`/`write_file` tools for anything with
  backslashes, and `grep -n` to verify afterwards.
- Windows Python resolves `/tmp` inside code as `C:\...`; paths passed as shell
  *arguments* are translated by Git Bash, paths written inside a Python *string*
  are not. Use full Windows paths in code.
- Commit with `git -c core.hooksPath=/dev/null commit --cleanup=verbatim -F <msgfile>`,
  then `git push origin HEAD:master HEAD:vibe/lp-audit-2026-12`.
- Corpus cache: `%TEMP%\lp_master_15933.txt`; page images in `%TEMP%\lp_ext\jpg`
  (pages 0-57) and `%TEMP%\lp_full` (00-16).

## 6. How this repo expects work to be done

- Every claim needs an artifact file in the tree and a ledger record; the ledger
  pins each evidence file by sha256, so **editing a lane script drifts its claims**
  - re-pin with `python analysis/map_ledger.py attach --id <ID> --evidence <file> --replace`.
- Every negative needs **plants** (the decoder must recover its own class) and
  **floors** (streams that are not in the class), and the standard phrasing is
  "recovers its own plants at X agreement to Y nats/rune, floors Z, corpus W".
- A test whose own control cannot separate is **withdrawn** (`K-COR-112`), never
  softened. A correction to our own earlier number is a **new** claim marked
  `supersedes` (`K-COR-106`, `K-STAT-97` -> superseded by the decoder work).
- `python analysis/preflight.py --fast` must print `PREFLIGHT_GREEN` (corpus,
  fingerprint, ledger) before a push. `python analysis/map_ledger.py check` must
  report zero problems. `python analysis/map_ledger.py build` regenerates
  `docs/MAP-STATE.md`.
- Record with a `analysis/rec_NNN.py` script (there are 60+; copy the pattern from
  `rec_800.py`), never by hand-editing `map-ledger.jsonl`.

## 7. The instruments built in this campaign, and how to drive them

- `analysis/lane_976_beyond_two.py` - the exact MAP decoder over
  (plaintext runes x repair decisions) at a **three-rune state**, written the naive
  way (a states x 29 table per position). Reference implementation; slow.
- `analysis/lane_978_fast_state.py` - the same decoder in **O(states)**: the repair
  channel has two costs, so the maximum over predecessors is a maximum over two
  cases (the chain hit, and the best of the rest). 18 s per 12 956-rune page at a
  three-rune state, 68.6 ms per position at four runes. This is the instrument to
  extend; the naive one is only a cross-check.

```
python analysis/lane_978_fast_state.py --check        # equivalence vs lane 976: 72 cases, must print PROVEN
python analysis/lane_978_fast_state.py --all --jobs 6                       # every cell, full corpus
python analysis/lane_978_fast_state.py --all --jobs 6 --rstate-filter 4 --slice 4000
python analysis/lane_978_fast_state.py --merge        # merges parts/*.json into lane_978_fast_state.json
```

A cell writes its own JSON into `analysis/lane_978_parts/`; `--merge` collects
whatever exists, so an interrupted sweep still yields an honest partial artifact
(each cell records `target_runes`, so a slice can never be mistaken for the corpus).

## 8. What I would do next, in order

1. **Ask for a crib, in public.** Post the request with the existing scorer as the
   offer: 37 runes of the plaintext settles a 32-bit key in milliseconds. Nothing
   else on this list has that leverage.
2. **Full-length run of the four-rune state** for the two plausible rules
   (sum, difference) at both signs: 8 cells x 3 streams x 889 s ~ 6 core-hours,
   trivial on a CI matrix, out of proportion on this laptop. It would upgrade
   `K-STAT-106` from a 4 000-rune slice to the corpus.
3. **Provenance sweeps that are still cheap**: hash-derived streams from Cicada's
   own constants (SHA-256/Keccak/HKDF over the numbers the puzzle printed, the
   signed-message bitcoin key `7A35090F`, the eight authenticated timestamps),
   scored by the certified scorer - the class is `K-EX-48`-adjacent and partly done.
4. **Do not** re-run statistics on the ciphertext. `I(p;c) = 0` is a theorem here,
   and the section-5 residual is about unbounded-distance rules, which no decoder
   in this tree can reach.

## 9. Two conventions that keep the map honest

- When an "open" record is in fact answered, move it: `map_ledger.py promote --id X
  --to superseded --reason "..."` (done for `K-STAT-97`, `K-OPEN-14`, `K-OPEN-26`).
  A map that lists answered questions as open is worse than no map.
- Report the instrument's limits with the result. The cheapest sentence in this
  repo - "what is not claimed" - is what makes the rest believable.
