# Inputs: what is committed, what must be fetched, and how to check you have the same text

Every number in this tree is counted against one text. If your copy of an input differs by a byte, every count in the ledger is a count of a
different object — which is why this file exists (raised by the external audit of 2026-12-16, finding `K-AUD-04`).

## The corpus — committed, and checked by the loader

| Path | SHA-256 | Note |
|---|---|---|
| `data/krisyotam_runes.txt` | `5e0003aa7f7dde3b238d17c5f964790dbf6bf9db5edacc4a5ec0bad81c6f4bce` | The canonical transcription. `analysis/corpus_canonical.py` refuses to load anything that does not give 12 956 runes and 86 doublets. |

## The English model text — **not** committed, with a committed fallback

| Path | SHA-256 | Status |
|---|---|---|
| `data/kjv.txt` | `0f1a83cbcdc1d3fae6bcc3daaa496d4fa723fcce9526e84e20df12ae33fda986` | 4.4 MB King James text, deliberately untracked (`.gitignore`). Fetch or supply it for the exact numbers in older artifacts. |
| `data/keys/armada19/bible_douay_rheims.txt` | committed | First fallback, used automatically when `data/kjv.txt` is absent; `lane_834.english_source()` prints which source it used. |

The fallback keeps every lane runnable in a fresh clone. Numbers measured on the fallback can differ in the last digits from numbers measured on
the KJV; an artifact that matters names the source.

## Word lists and other derived inputs — committed

| Path | SHA-256 |
|---|---|
| `data/words_top10k.txt` | `9c965d384526facc59260e94f8ccff1582633fa385004abe1455ed457062acbc` |

`analysis/lane_852_hash_keys.py` now **fails closed** if this list is missing or shorter than the requested word count, because its coverage is a
function of the list and a silently smaller family is a false negative.

## Key texts — committed

`data/keys/**` holds the keytext library (public domain). The two files the benchmark plants with are committed on purpose; see the comment at
the top of `.gitignore`.

## How to check your copy

```bash
cd liber-primus
sha256sum data/krisyotam_runes.txt data/words_top10k.txt     # compare with the table above
python3 analysis/corpus_canonical.py                          # 12956 runes, 55 pages, 86 doublets
bash analysis/preflight.sh                                    # 36 checks
```

If `preflight.sh` is red in a fresh clone, the cause is an input, not a claim: open the failing check, read which path it wanted, and compare
its SHA-256 here before changing anything. Do not "fix" a hash to make a check pass — that converts a missing input into a false claim.
