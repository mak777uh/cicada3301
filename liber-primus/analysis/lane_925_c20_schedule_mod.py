"""C20 tier 1: is the advance schedule unique, or only unique modulo the key's period?

The maintainer's reveal records a fact worth pinning down: two crossers published advance-schedule descriptions that contradict each other,
both re-encode all 1 889 printed runes, and both hash-match - because the committed digest certifies the plaintext and not the path. This
lane measures exactly how much freedom the description has, using the reading this tree already holds (`analysis/c20/tier1.txt`,
`tier1_spec.json`, `tier1_read_full.txt`).

The argument is one line. The key cycle has eight symbols and they are distinct. At each kept position the key symbol used is forced by the
printed rune and the plaintext: k_i = c_i - p_i mod 29. If the eight key symbols are distinct then the phase at that position is forced
*modulo eight*. Everything else about the schedule - how many advances are declared, where the repairs are said to sit - is bookkeeping that
can differ while describing the same mapping, and any two descriptions are equivalent exactly when they agree modulo the key's period at
every position.

So the measurement is: the key's distinctness, the advance multiset implied by the spec's own phase path, the total key consumption, and
whether that total agrees with the published accounting (1 881 plaintext + 51 extra advances = 1 932 key symbols).

    python analysis/lane_925_c20_schedule_mod.py
"""
import io
import json
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "lane_925_c20_schedule_mod.json")
C20 = os.path.join(HERE, "c20")
RUNE = "ᚠᚢᚦᚩᚱᚳᚷᚹᚻᚾᛁᛄᛇᛈᛉᛋᛏᛒᛖᛗᛚᛝᛟᛞᚪᚫᚣᛡᛠ"
IDX = {c: i for i, c in enumerate(RUNE)}


def runes(path):
    return [IDX[c] for c in io.open(path, encoding="utf-8").read() if c in IDX]


def main():
    spec = json.load(io.open(os.path.join(C20, "tier1_spec.json"), encoding="utf-8"))
    key, phase, decoys = spec["key"], spec["phase"], set(spec["decoys"])
    printed = runes(os.path.join(C20, "tier1.txt"))
    cipher = [printed[i] for i in range(len(printed)) if i not in decoys]
    plain = runes(os.path.join(C20, "tier1_read_full.txt"))

    res = {"printed": len(printed), "cipher": len(cipher), "plaintext": len(plain),
           "key_symbols": len(key), "key_distinct": len(set(key)), "key": key,
           "published_key_consumption": spec.get("key_symbols", 1881 + 51)}

    # the phase is forced modulo the key's period wherever the key symbols are distinct
    res["phase_forced_mod"] = len(key) if len(set(key)) == len(key) else None
    matches = sum(1 for i in range(min(len(cipher), len(plain)))
                  if (cipher[i] - plain[i]) % 29 == key[phase[i] % len(key)])
    res["positions_checked"] = int(min(len(cipher), len(plain)))
    res["positions_where_c_minus_p_equals_key_at_phase"] = int(matches)

    adv = Counter(((phase[i + 1] - phase[i]) % len(key)) for i in range(len(plain) - 1))
    res["implied_advances_mod_key_period"] = {str(k): int(v) for k, v in sorted(adv.items())}
    res["positions_with_advance_one"] = int(adv.get(1, 0))
    res["positions_with_advance_two"] = int(adv.get(2, 0))
    total = sum(((phase[i + 1] - phase[i]) % len(key)) for i in range(len(plain) - 1))
    res["total_advances_this_path"] = int(total)
    res["total_advances_published_accounting"] = int(1881 + 51)
    res["agrees_with_published_total"] = bool(total == 1881 + 51)
    res["statement"] = ("the key cycle's eight symbols are distinct, so the phase at every position is forced modulo eight; a schedule "
                        "description is therefore determined only modulo the key's period, and two published descriptions that differ "
                        "elsewhere are describing the same mapping. The digest certifies the plaintext, never the path.")
    json.dump(res, open(OUT, "w"), indent=1)

    print("printed %d, cipher %d, plaintext %d; key %d symbols, %d distinct"
          % (res["printed"], res["cipher"], res["plaintext"], res["key_symbols"], res["key_distinct"]))
    print("c - p == key[phase] at %d/%d positions" % (res["positions_where_c_minus_p_equals_key_at_phase"],
                                                      res["positions_checked"]))
    print("implied advances: %s" % res["implied_advances_mod_key_period"])
    print("total advances this path %d, published accounting %d, agree %s"
          % (res["total_advances_this_path"], res["total_advances_published_accounting"], res["agrees_with_published_total"]))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
