#!/usr/bin/env python3
"""The panel pin, checked: the committed panel and its export must agree to the byte, and all nine registers must load.

Variant (a) of the December panel recovery is to treat the panel as a pinned artifact instead of rebuilding it from corpora, one of
which (Welsh, 524 561 B, sha256 4b3fd926...) is lost. A pin is only worth anything if it is checked, so this does three things and
fails loudly on any of them:

  1. loads the panel through the same `adjudicate` module the oracle uses;
  2. requires nine registers, by name;
  3. recomputes the sha256 of the 9x24389 little-endian float32 export **from panel.npz** and compares it with the committed
     `panel_lm.f32`.

Exit 0 means: on this host, the instrument the bars were computed against is the instrument that is present.

    python3 analysis/lane_744_panel_pin.py
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "analysis", "round27", "P2-harness"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round25", "compute-tail"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round19", "I2"))

EXPECTED_REGISTERS = ["EN_MODERN", "EN_KJV", "LP1_REAL", "LATIN", "OE", "DE", "CY", "EN_HALFVOWEL", "EN_NOVOWEL"]
EXPORT = os.path.join(ROOT, "analysis", "round27", "P1-engine", "panel_lm.f32")
NPZ = os.path.join(ROOT, "analysis", "round19", "I2", "models", "panel.npz")


def main():
    import pyref                                     # imports the pipeline verbatim, as the oracle does
    panel = pyref.AD.panel()
    names = list(panel.registers)
    digests = {"panel_npz": hashlib.sha256(open(NPZ, "rb").read()).hexdigest(),
               "panel_lm_f32": hashlib.sha256(open(EXPORT, "rb").read()).hexdigest(),
               "recomputed_from_npz": pyref.expected_lm_sha256()}
    ok_registers = names == EXPECTED_REGISTERS
    ok_pin = digests["panel_lm_f32"] == digests["recomputed_from_npz"]
    print("registers (%d): %s" % (len(names), ", ".join(names)))
    for k, v in digests.items():
        print("  %-20s %s" % (k, v))
    print("nine registers: %s" % ok_registers)
    print("pin consistent: %s" % ok_pin)
    out = {"registers": names, "digests": digests, "nine_registers": ok_registers, "pin_consistent": ok_pin}
    json.dump(out, open(os.path.join(HERE, "lane_744_panel_pin.json"), "w"), indent=1)
    if not (ok_registers and ok_pin):
        print("PANEL PIN BROKEN")
        return 1
    print("PANEL PIN OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
