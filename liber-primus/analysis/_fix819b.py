import io

p = "analysis/lane_819_clock_repair.py"
s = io.open(p, encoding="utf-8").read()

start = s.index("def encode(plain, keystream, supp=SUPP, seed=5):")
end = s.index("def screen_batch(")

new = '''def encode(plain, keystream, supp=SUPP, seed=5):
    """The key index is the position plus the fire count, which is the state the screen carries.

    Written wrong the first time - the position was left out, so the plant used keystream[j] with j the fire count alone - and the plant died at the screen. The
    same class of error as the one in lane_817: the model has two terms and a generator that drops one still looks plausible until a plant runs.
    """
    rng = random.Random(seed)
    out, fires = [], 0
    for i, p in enumerate(plain):
        j = i + fires
        c = (p + keystream[j]) % N
        tries = 0
        while out and c == out[-1] and rng.random() < supp and tries < 40:
            fires += 1
            tries += 1
            j = i + fires
            c = (p + keystream[j]) % N
        out.append(c)
    return out, fires


'''

s = s[:start] + new + s[end:]
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("encode fixed: index is position plus fires")
