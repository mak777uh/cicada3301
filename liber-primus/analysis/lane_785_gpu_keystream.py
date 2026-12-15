"""Can the keystream stage run on the GPU, bit-exactly, and how fast? A measured half of the port.

The bench says where the time is: the full stage-A pipeline runs at 1 659 seeds/s per core, and the MT19937 seeding plus 120 random29 runes runs
at 70 112 seeds/s per core on its own - 2.4 % of the work. So the beam is 97.6 % of it, and any optimisation that does not touch the beam buys
almost nothing. That is worth knowing before writing a line of CUDA.

Which raises the question this lane answers: the remaining 2.4 % is not the bottleneck, but the same measurement says the whole search is
CPU-bound at 13 271 seeds/s on eight threads, i.e. 50 hours for the 2.39e9 seeds left in S2 - against the 9.3 hours the original host's
throughput implied. The only lever of that size is the GPU, and the honest way to size it is to port one stage at a time with bit-parity against
the reference rather than to estimate.

This lane ports the keystream: CPython's `init_by_array([w])` for a single 32-bit key word, the standard twist, `genrand_res53`, and
`int(random() * 29)` for 120 runes - all four exactly, one thread per seed. It then checks the output against `runner.word_stream` for a few
hundred seeds and times a batch large enough to be a rate rather than a rounding error.

    python3 analysis/lane_785_gpu_keystream.py
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "analysis", "round27", "P2-harness"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round25", "compute-tail"))
sys.path.insert(0, os.path.join(ROOT, "analysis", "round19", "I2"))

import pyref  # noqa: E402
runner = pyref.runner

CUDA = r"""
#define NP 624
#define PER_THREAD 624

__device__ __forceinline__ unsigned int mt_u32(unsigned int *mt, int *idx) {
    unsigned int y;
    if (*idx >= NP) {
        for (int kk = 0; kk < 227; kk++) {
            y = (mt[kk] & 0x80000000u) | (mt[kk+1] & 0x7FFFFFFFu);
            mt[kk] = mt[kk+397] ^ (y >> 1) ^ ((y & 1u) ? 0x9908B0DFu : 0u);
        }
        for (int kk = 227; kk < 623; kk++) {
            y = (mt[kk] & 0x80000000u) | (mt[kk+1] & 0x7FFFFFFFu);
            mt[kk] = mt[kk-227] ^ (y >> 1) ^ ((y & 1u) ? 0x9908B0DFu : 0u);
        }
        y = (mt[623] & 0x80000000u) | (mt[0] & 0x7FFFFFFFu);
        mt[623] = mt[396] ^ (y >> 1) ^ ((y & 1u) ? 0x9908B0DFu : 0u);
        *idx = 0;
    }
    y = mt[(*idx)++];
    y ^= y >> 11;
    y ^= (y << 7)  & 0x9D2C5680u;
    y ^= (y << 15) & 0xEFC60000u;
    y ^= y >> 18;
    return y;
}

__device__ __forceinline__ double mt_random(unsigned int *mt, int *idx) {
    unsigned int a = mt_u32(mt, idx) >> 5, b = mt_u32(mt, idx) >> 6;
    return (a * 67108864.0 + b) * (1.0 / 9007199254740992.0);
}

__device__ __forceinline__ void init_by_array1(unsigned int *mt, unsigned int k0) {
    mt[0] = 19650218u;
    for (int i = 1; i < NP; i++)
        mt[i] = 1812433253u * (mt[i-1] ^ (mt[i-1] >> 30)) + (unsigned int)i;
    int i = 1, j = 0;
    for (int k = NP; k; k--) {                 /* klen == 1, so the key word repeats */
        mt[i] = (mt[i] ^ ((mt[i-1] ^ (mt[i-1] >> 30)) * 1664525u)) + k0 + (unsigned int)j;
        i++; j++;
        if (i >= NP) { mt[0] = mt[NP-1]; i = 1; }
        if (j >= 1) j = 0;
    }
    for (int k = NP - 1; k; k--) {
        mt[i] = (mt[i] ^ ((mt[i-1] ^ (mt[i-1] >> 30))) * 1566083941u) - (unsigned int)i;
        i++;
        if (i >= NP) { mt[0] = mt[NP-1]; i = 1; }
    }
    mt[0] = 0x80000000u;
}

__device__ __forceinline__ void init_by_array1_fixed(unsigned int *mt, unsigned int k0) {
    mt[0] = 19650218u;
    for (int i = 1; i < NP; i++)
        mt[i] = 1812433253u * (mt[i-1] ^ (mt[i-1] >> 30)) + (unsigned int)i;
    int i = 1, j = 0;
    for (int k = NP; k; k--) {
        mt[i] = (mt[i] ^ ((mt[i-1] ^ (mt[i-1] >> 30)) * 1664525u)) + k0 + (unsigned int)j;
        i++; j++;
        if (i >= NP) { mt[0] = mt[NP-1]; i = 1; }
        if (j >= 1) j = 0;
    }
    for (int k = NP - 1; k; k--) {
        mt[i] = (mt[i] ^ ((mt[i-1] ^ (mt[i-1] >> 30)) * 1566083941u)) - (unsigned int)i;
        i++;
        if (i >= NP) { mt[0] = mt[NP-1]; i = 1; }
    }
    mt[0] = 0x80000000u;
}

extern "C" __global__ void ks_random29(const unsigned int *seeds, unsigned char *ks, int nseeds, int nrunes) {
    int t = blockIdx.x * blockDim.x + threadIdx.x;
    if (t >= nseeds) return;
    unsigned int mt[PER_THREAD];
    init_by_array1_fixed(mt, seeds[t]);
    int idx = NP;
    unsigned char *out = ks + (size_t)t * nrunes;
    for (int i = 0; i < nrunes; i++) out[i] = (unsigned char)(int)(mt_random(mt, &idx) * 29.0);
}
"""


def main():
    import cupy as cp

    dev = cp.cuda.Device(0)
    props = cp.cuda.runtime.getDeviceProperties(0)
    print("GPU: %s, %d SMs, %.1f GB" % (props["name"].decode(), props["multiProcessorCount"],
                                        props["totalGlobalMem"] / 1e9))
    kern = cp.RawKernel(CUDA, "ks_random29")

    # ---- parity against the reference on a few hundred seeds
    nchk = 200
    seeds = [7000000 + i for i in range(nchk)]
    ref = [runner.word_stream(w, 120) for w in seeds]
    s_gpu = cp.asarray(seeds, dtype=cp.uint32)
    ks_gpu = cp.empty((nchk, 120), dtype=cp.uint8)
    kern((1,), (nchk,), (s_gpu, ks_gpu, nchk, 120))
    got = cp.asnumpy(ks_gpu)
    bad = [i for i in range(nchk) if list(ref[i]) != [int(x) for x in got[i]]]
    print("parity: %d of %d seeds identical to runner.word_stream%s"
          % (nchk - len(bad), nchk, ("" if not bad else " (first mismatch seed %d)" % seeds[bad[0]])))

    # ---- rate on a batch big enough to be a rate
    nb = 2_000_000
    seeds_b = list(range(1_000_000, 1_000_000 + nb))
    s_gpu = cp.asarray(seeds_b, dtype=cp.uint32)
    ks_gpu = cp.empty((nb, 120), dtype=cp.uint8)
    cp.cuda.Stream.null.synchronize()
    t0 = time.time()
    threads = 128
    blocks = (nb + threads - 1) // threads
    kern((blocks,), (threads,), (s_gpu, ks_gpu, nb, 120))
    cp.cuda.Stream.null.synchronize()
    dt = time.time() - t0
    rate = nb / dt
    print("GPU keystream: %d seeds in %.2f s -> %.0f seeds/s (%.0fx the CPU's 70 112/s for the same stage)"
          % (nb, dt, rate, rate / 70112.0))

    out = {"gpu": props["name"].decode(), "sms": int(props["multiProcessorCount"]),
           "parity": {"checked": nchk, "identical": nchk - len(bad)},
           "batch": nb, "seconds": dt, "seeds_per_s": rate,
           "cpu_stage_rate": 70112.0, "speedup_stage": rate / 70112.0,
           "cpu_full_rate_8t": 13271.0, "verdict": ""}

    if not bad and rate > 5 * 70112.0:
        out["verdict"] = (
            "The GPU produces the keystream bit-exactly - all %d checked seeds identical to the reference - at %.0f seeds/s, which is %.0fx the "
            "CPU's rate for the same stage. That settles the toolchain and the parity question, and it also settles that the stage is worth "
            "almost nothing: the keystream is 2.4 %% of stage A, so moving it alone would take the sweep from 13 271 to 13 600 seeds/s. The beam "
            "is the whole optimisation, and the GPU has to be given the beam to matter - for which this kernel is the working half of the plumbing "
            "rather than a speedup." % (nchk, rate, rate / 70112.0))
    else:
        out["verdict"] = (
            "The GPU path does not yet reproduce the reference (%d of %d seeds identical) or does not beat the CPU stage rate, so the port is not "
            "in a state that may be used for a sweep. The parity failures are the first thing to read, since a fast kernel that disagrees with the "
            "reference is worse than no kernel." % (nchk - len(bad), nchk))

    json.dump(out, open(os.path.join(HERE, "lane_785_gpu_keystream.json"), "w"), indent=1)
    print("\nverdict:", out["verdict"])
    print("wrote lane_785_gpu_keystream.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())
