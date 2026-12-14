# Upstream sync, 2026-12-14: thirteen commits, one benchmark we can use, one construction class we cannot

Last look was `d2d930e` (2026-12-12 22:02Z), recorded in `UPSTREAM-SYNC-2026-12-13.md`. Upstream is now
`a571a66f` (2026-12-13 21:09Z). This is not a merge — our history still shares no ancestor with
`Dukotah/cicada3301` — it is an inventory of what changed, what bears on our map, and what we do with it.

## What changed

| commit | what it says | does it touch us |
|---|---|---|
| `a571a66f` | C17 rev2 stage at sealed seeds handed to independent verification (#31) | indirectly: names a construction class we have not modelled |
| `fbc0a31d` | C18 bound direction met; `R49-C9-REALPAGE-KEYFAMILIES` entered; ledger 441 → 443 | yes: independent null audit, and it is the same family of mistake `K-INST-242` records |
| `d9b283ff` | R49 C9 real-page V-NULL/V-BACK key families: 22/22 negative at power 1.00 | yes: the same class as our `K-INST-231`/`K-INST-233` |
| `28855c9f` | C18: 28-direction null audit battery | yes: a cross-check on our null construction rule |
| `ddbc2f45` | Challenges C19–C22 opened; C1/C6 crossed, C17 provisionally crossed | yes: C20 is new and directly usable |
| `61e662f6`, `fef39325` | C20: sealed mock book, three tiers, hash commitments, checker | **yes: an external LP2-shaped benchmark with a ground truth** |
| `73f22cc1` | C21: blind re-solve of LP1 | no: LP1 is already solved here |
| `624855af`, `8a38715f` | C19: second-implementation challenge | no: no ciphertext of ours to check |
| `db5128f0`, `eb20dbab` | C22: T7 location checker, in-house 0/8 | noted only |
| `406ee410`, `fb0d95a2` | relikd book-page map restored | no: our cross-check (`K-COR-13`) already found the transcriptions identical |
| `5dbdcbb0`, `2e0e4652` | R49 T1/T1c: library running keys at every offset (84 of 99 texts, 0 flags); PHP mt_rand 2^32; bash orbit; keyskip2 | yes: **extends our library closure to every offset, 99 texts** |

## What we adopt, and why

**C20 tier 1 as an external calibration target.** This is the first target in this project whose plaintext we
did not build ourselves and whose construction is disclosed. Tier 1 is a periodic-keyword Vigenère cipher run
through an LP2 doublet filter with F interrupters — the exact class our ladder claims to read — at 1 889 printed
runes. `analysis/lane_592_c20_tier1.py` vendors the public files into `analysis/c20/`, verifies each against its
committed sha256 before reading a byte, strips the interrupters, sweeps lengths 2 to 40 with our own climb, and
checks every candidate against the published commitments using the checker's normalisation (rune indices as two
ASCII digits, sha256 per 100-rune block). A block match is a verdict that does not depend on our bar, which is
the point: it can only confirm or embarrass the instrument.

The tier's own file already matches its commitment (`f9726509…`), so the vendored copy is byte-identical to what
was published.

**The library closure gets a wider reading.** Upstream's `R49-W2-LENMATCH` scans every key text as a running key
at *every* offset, 99 texts, and adds 346 351 windows with zero LP2 hits. Our `K-INST-237` read 87 texts with
the screen's top offsets only. Their result does not replace ours (different screen, different bar) but it covers
the offset dimension we sampled. Recorded as coverage, not as agreement.

## What we do not adopt

**C20 tiers 2 and 3.** Both require recovering a key that is deliberately outside every key source in either
repository. Our whole map says what that means: the only place a positive is possible without a new idea is a
key source someone has already enumerated, and tiers 2–3 are constructed so that no such source is the key.
Reading them blind would measure our search space, which upstream has already measured for us with the same
negative.

**C17's V-PRODUCT, V-PREFIX and V-INTERVAL.** These are three constructions shown *not* to be compositions of the
four committed members, passing law, opacity, readability and hygiene at two sealed seeds. That is a real
contribution and it is also outside what our instruments model: `K-INST-220` closes the additive space by a floor
inequality on the doublet rate, and these are not additive — they are V-operators with product, prefix or
interval structure. Until one is written down as a generator, there is nothing here to test, and inventing an
interpretation would be measuring our guess. Triaged into `docs/AUDIT-PLAN.md` as a standing row with that
reason, so the next reader does not think it was overlooked.

**C18's 28-direction battery.** Their construction is a null audit over orthogonal statistics; ours
(`K-INST-242`) is a single rule about which object the null must be computed on. The two agree in spirit and we
cannot adopt theirs without importing a null model we have not checked. Noted as corroboration.
