Independent confirmation, using your own code rather than ours.

```shell
git clone --depth 1 https://github.com/Dukotah/cicada3301
cd cicada3301
# reading.txt = the 1882-rune plaintext, analysis/c20/tier1_read_lane660.txt in our repo
python3 challenges/c20_mock_book.py --tier 1 --plaintext reading.txt
```

```
tier 1: 1882 runes read, 19 blocks of 100; sha256 6cb38ca9b02f9317...
PARTIAL: 18 of your 19 blocks match a committed block hash. Post the method on the board;
partial blocks are credited, the finish line is the full hash.
```

So the eighteen blocks do not depend on our serialization, our rune table or our hashing — your checker reads the rune file
and gets the same count. The whole-text digest differs from ours (`6cb38ca9…` here against our `c61c3b75…`) because the two
agree on blocks 0–17 and differ in the tail, which is the same single block the reader reports as missing.

One detail that came out of running your checker and is worth writing down, because it cost us time earlier: the plaintext
uses the digraph runes, so "meant" is four runes (M, EA, N, T) and not five. Any comparison of a reading against an English
letter count is off by the number of digraphs, and a length argument built on letters rather than runes will be wrong in
exactly the way ours was.

No change to the verdict: 18 of 19, tail open, whole-text hash not matched.
