#!/usr/bin/env bash
# Preflight: one command, and it either says PREFLIGHT_GREEN or names the instrument that is red.
#
# Adopted from marfagenez's `run.sh preflight`: every section here is an instrument, an instrument prints what did not agree, and
# no section may fail silently. Run from anywhere; it walks to the repository root first.
set -u
cd "$(dirname "$0")/.." || exit 2

pass=0
fail=0
log=$(mktemp)

run() {
  name=$1
  shift
  if "$@" >"$log" 2>&1; then
    printf '  ok    %s\n' "$name"
    pass=$((pass + 1))
  else
    printf '  RED   %s\n' "$name"
    sed 's/^/          /' "$log" | tail -6
    fail=$((fail + 1))
  fi
}

printf 'preflight in %s\n' "$(pwd)"
run "ledger check (strict)"            python3 analysis/map_ledger.py check
run "ledger gate probes (9 defects)"   python3 analysis/gate_probes.py
run "every artifact reaches the ledger"   python3 analysis/check_artifact_claims.py
run "every flag list is registered"     python3 analysis/check_flag_lists.py
run "control gate report"              python3 analysis/control_gate.py
run "citation lint"                    python3 analysis/lint_citations.py
run "tier 1 reader (hash match)"       python3 analysis/c20/read_tier1.py
run "documented numbers vs artifacts"  python3 analysis/check_doc_numbers.py
run "runtime rule still in the tree"   python3 analysis/check_runtime_rule.py
run "cpu budget respected"             python3 analysis/check_cpu_budget.py
run "gate scripts import cleanly"      python3 analysis/check_imports.py
run "inherited rig: solved pages"      python3 tests/validate.py
run "oracle self-test"                 python3 verify_solution.py --selftest
run "plant-and-recover gates"          python3 analysis/run_bench.py
run "null.py doctests (length law)"    python3 -m doctest benchmark/null.py
run "panel pin (round 27)"             python3 analysis/lane_744_panel_pin.py
run "grind27 patch compiles"           python3 analysis/lane_745_grind_compile.py
run "status consistency"               python3 analysis/check_status_consistency.py
run "evidence paths resolve"           python3 analysis/check_evidence_paths.py
run "lean core re-checked"             python3 analysis/lane_756_lean_axioms.py
run "lean numbers live"                python3 analysis/lane_762_lean_numbers.py
run "audit findings register"          python3 analysis/check_audit_findings.py
run "generated indexes current"        python3 analysis/build_indexes.py --check
run "impact plan current"              python3 analysis/build_plan.py --check
run "probe gate fails closed"          python3 tests/test_probe_gate.py
run "device matrix current"          python3 analysis/device_matrix.py --check
run "launch gate fails closed"       python3 tests/test_launch_gate.py
run "no run bypasses the gate"       python3 analysis/check_launch_gate.py
run "optimisation cookbook honest"   python3 analysis/check_opt_cookbook.py
run "closure map current"             python3 analysis/lane_791_closure_map.py
run "lean loop current"               python3 analysis/lane_794_lean_loop.py --check
run "cycle page current"              python3 analysis/three_lanes.py --check
run "elephant map current, no debt"   python3 analysis/elephant_map.py --check
run "elephant view current"            python3 analysis/elephant_view.py --check
run "elephant gate (map vs source)"    python3 analysis/elephant_gate.py
run "loader taint marked, not inherited" python3 analysis/loader_taint.py --check
run "re-partition preserves the lane" python3 tests/test_reband.py
run "hit accounting survives a restart" python3 tests/test_hit_accounting.py

rm -f "$log"
if [ "$fail" -eq 0 ]; then
  printf 'PREFLIGHT_GREEN: %d checks\n' "$pass"
  exit 0
fi
printf 'PREFLIGHT_RED: %d of %d checks failed\n' "$fail" "$((pass + fail))"
exit 1
