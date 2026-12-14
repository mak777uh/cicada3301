"""Patch grind27's hit accounting so a restart cannot desynchronise the counter from the flag.

The round-27 contradiction (HIT-CANDIDATE.json flags a seed, STATUS.json reports zero hits) is structural: the count lives in
G_NHITS, which is zeroed when a lane starts and never restored, while load_lane_state() restores cursors and best_pmax. Because the
flagged seed sits 284M behind the resumed cursor, the counter can never become non-zero again.

This patch, following the external audit's recommendation and the file's own idioms:

  1. append-only per-lane log `hits_<lane>.jsonl`, one line per claim-bar crosser, fflush+fsync like the candidate log;
  2. `restore_hits()` on resume, rebuilding G_NHITS and G_HITS from that log;
  3. STATUS.json reports `n_claim_bar_hits` from the log on disk, and keeps the in-memory value beside it, so a desync is visible
     instead of silent.

It is applied textually and then compiled with `gcc -fsyntax-only` by analysis/lane_745_grind_compile.py - the engine cannot be
*run* here without its data paths, which is stated rather than glossed.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(HERE, "round27", "P1-engine", "grind27.c")

NEW_FUNCS = '''
/* --- persistent hit accounting (round-27 post-mortem, 2026-12-14) -------------------------------
 * G_NHITS lives in memory and is zeroed at lane start, while the hit list is persistent, so a restart made STATUS.json report
 * zero hits while HIT-CANDIDATE.json still flagged one. The log below is the source of truth: append-only, fsynced, re-read on
 * resume. n_claim_bar_hits in STATUS comes from the file, not from the counter.
 */
static void append_hit_line(const Lane *ln, uint64_t seed, double pmax) {
    char p[1200]; snprintf(p, sizeof p, "%s/hits_%s.jsonl", G_RUNDIR, ln->name);
    FILE *f = fopen(p, "a");
    if (!f) return;
    fprintf(f, "{\\"lane\\": \\"%s\\", \\"seed\\": %llu, \\"pmax\\": %.17g}\\n",
            ln->name, (unsigned long long)seed, pmax);
    fflush(f);
    fsync(fileno(f));
    fclose(f);
}

static int count_hit_lines(const Lane *ln) {
    char p[1200]; snprintf(p, sizeof p, "%s/hits_%s.jsonl", G_RUNDIR, ln->name);
    FILE *f = fopen(p, "r");
    if (!f) return 0;
    int n = 0, c;
    while ((c = fgetc(f)) != EOF) if (c == '\\n') n++;
    fclose(f);
    return n;
}

/* rebuild G_NHITS/G_HITS from the log: the in-memory counter starts at zero on every process */
static void restore_hits(const Lane *ln) {
    char p[1200]; snprintf(p, sizeof p, "%s/hits_%s.jsonl", G_RUNDIR, ln->name);
    FILE *f = fopen(p, "r");
    if (!f) return;
    char line[512];
    int seen = 0;
    while (fgets(line, sizeof line, f)) {
        unsigned long long seed = 0; double pmax = 0.0;
        const char *sp = strstr(line, "\\"seed\\":");
        const char *pp = strstr(line, "\\"pmax\\":");
        if (!sp || !pp) continue;
        seed = strtoull(sp + 7, NULL, 10);
        pmax = strtod(pp + 7, NULL);
        seen++;
        if (G_NHITS < MAX_HITS) { G_HITS[G_NHITS].seed = seed; G_HITS[G_NHITS].pmax = pmax; G_NHITS++; }
    }
    fclose(f);
    if (seen) printf("restored %d claim-bar hit(s) from hits_%s.jsonl (memory counter was 0)\\n", seen, ln->name);
}
'''


def main():
    src = open(TARGET, encoding="utf-8").read()
    if "append_hit_line" in src:
        print("already patched")
        return 0

    # 1. new helpers, inserted after write_hits_file
    anchor = "static void write_status(const Lane *ln, int final) {"
    assert anchor in src
    src = src.replace(anchor, NEW_FUNCS + "\n" + anchor, 1)

    # 2. STATUS derives the count from the log
    old = """    uint64_t done = 0, cov = 0, cand = 0;
    double best = -1e30; uint64_t bw = 0;"""
    new = """    uint64_t done = 0, cov = 0, cand = 0;
    double best = -1e30; uint64_t bw = 0;
    int nhits_disk = count_hit_lines(ln);          /* the log is the source of truth, not G_NHITS */"""
    assert old in src
    src = src.replace(old, new, 1)

    old = """               \" \\\"n_claim_bar_hits\\\": %d, \\\"throughput_seeds_per_s\\\": %.1f},\\n\","""
    new = """               \" \\\"n_claim_bar_hits\\\": %d, \\\"n_claim_bar_hits_memory\\\": %d,\"
               \" \\\"throughput_seeds_per_s\\\": %.1f},\\n\","""
    assert old in src, "status aggregate anchor missing"
    src = src.replace(old, new, 1)
    old = """            (unsigned long long)cand, G_NHITS, thr);"""
    new = """            (unsigned long long)cand, nhits_disk, G_NHITS, thr);"""
    assert old in src
    src = src.replace(old, new, 1)

    # 3. log every hit as it is registered
    old = """                        G_HITS[G_NHITS].seed = w; G_HITS[G_NHITS].pmax = o.pmax; G_NHITS++;
                        write_hits_file(ln);"""
    new = """                        G_HITS[G_NHITS].seed = w; G_HITS[G_NHITS].pmax = o.pmax; G_NHITS++;
                        append_hit_line(ln, w, o.pmax);
                        write_hits_file(ln);"""
    assert old in src
    src = src.replace(old, new, 1)

    # 4. resume restores the counter from the log
    old = """    load_lane_state(ln);"""
    new = """    load_lane_state(ln);
    restore_hits(ln);"""
    assert old in src
    src = src.replace(old, new, 1)

    open(TARGET, "w", encoding="utf-8").write(src)
    print("patched %s: append-only hit log, disk-derived counter, restore-on-resume" % TARGET)
    return 0


if __name__ == "__main__":
    sys.exit(main())
