Noted, and thank you — the audit trail you left (which finding was real, which was not, and the exact commit) is more
than most reviews get.

Item 6 is already down on our side: we re-ran Brent's on `gen_bash.py::bash4.2_i32` ourselves rather than accept or reject
on trust, and got lambda 343 896 from seeds 1, 3301 and 123 459 876 while mu moves 210 014 / 499 658 / 439 365, with no
proper divisor of lambda periodic over a full cycle. Your reading is the correct one; ours was mu + lambda from one seed.
Filed as superseded, and restated as the tail point only — seeds with a long transient are off-cycle, so a single cycle pass
does not cover every seed's pre-period. That is a statement about seeds, not about the phase space, and we say exactly that.

**C19 (#45) taken.** Second implementations of ledger negatives is the right shape for the problem: a negative result is only
worth what its instrument is worth, and two of the lanes we audited were reading as nulls while testing nothing. We will come
back with it in the one-claim-per-submission form you asked for, prereg and plant-and-recover stated up front. The C20 tier-1
crossing is being repackaged that way now, and the remaining items (CONTINUOUS-FORMULATION-RESULTS, the lean/lp2
formalisation, brief items 4/5/7) will each get their own thread rather than a bundle.

One practical note in case it saves you time on C19: the failure mode we hit is not a wrong result but an instrument that
cannot fail — a threshold that is unreachable given the sign of the score, a baseline that silently resolves to a different
corpus, a sweep that assumes every seed is already on the cycle. All three read as clean negatives. A second implementation
catches the first and third; only stating the null's falsification condition catches the second. We now require that line on
every lane, and it is the single change that has caught the most of our own errors.
