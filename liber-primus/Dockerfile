# LP2 audit environment.
#
# Status: written from the repository's own requirements and NOT built on the machine that wrote it (no Docker there). Treat it as untested until
# someone runs `docker build`. See docs/PREFLIGHT.md for what each gate checks and what remains unverified.
#
#   docker build -t lp2-audit .                    # python gates
#   docker build -t lp2-audit --target lean .      # adds `lake build` over lean/lp2
#   docker run --rm lp2-audit                      # runs analysis/preflight.py

FROM python:3.13-slim AS python

RUN apt-get update && apt-get install -y --no-install-recommends git curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir numpy==2.3.4 scipy==1.16.2 pillow==11.3.0

WORKDIR /work
COPY . /work

# 1 corpus        the transcription asserts itself: 12 956 runes, 86 doublets, or it refuses to load
# 2 fingerprint   filter strength recomputed from the corpus and printed for the log
# 3 ledger        zero problems, evidence pins included
# 4 scorer        an English plant at -2.965 against uniform at -3.995
# 5 dossier       every number in docs/MATH.md, recomputed
CMD ["python", "analysis/preflight.py"]


FROM python AS lean

# elan installs the toolchain named in lean/lp2/lean-toolchain; these proofs need no Mathlib
RUN curl -sSf https://raw.githubusercontent.com/leanprover/elan/master/elan-init.sh | sh -s -- -y --default-toolchain none
ENV PATH="/root/.elan/bin:${PATH}"

WORKDIR /work/lean/lp2
RUN lake build

WORKDIR /work
CMD ["python", "analysis/preflight.py", "--lean"]
