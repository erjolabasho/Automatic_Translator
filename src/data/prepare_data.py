import os, csv, random, hashlib, sys

sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from langdetect import detect
# from utils.text_cleaning import clean_pair, too_long_or_ratio_bad

import os, sys


random.seed(8)

def stable_hash(s):
    return hashlib.md5(s.encode("utf-8")).hexdigest()

def read_parallel_tsv(path):
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.rstrip(" ").split("	")
            if len(parts) >= 2:
                yield parts[0], parts[1]

def filter_and_dedup(pairs, src_lang="sq", tgt_lang="en"):
    seen = set()
    out = []
    for s, t in pairs:
        from src.utils.text_cleaning import clean_pair
        s, t = clean_pair(s, t)
        if not s or not t:
            continue
        try:
            if detect(s) != src_lang or detect(t) != tgt_lang:
                continue
        except:
            continue
        from src.utils.text_cleaning import too_long_or_ratio_bad
        if too_long_or_ratio_bad(s, t):
            continue
        key = stable_hash(s + "	" + t)
        if key in seen:
            continue
        seen.add(key)
        out.append((s, t))
    return out

def split_save(pairs, out_dir, prefix):
    os.makedirs(out_dir, exist_ok=True)
    random.shuffle(pairs)
    n = len(pairs)
    if n == 0:
        print("[WARN] Nuk ka çifte për t'u ruajtur.")
        return
    n_train = int(0.98 * n)
    n_dev = int(0.01 * n)
    train = pairs[:n_train]
    dev = pairs[n_train:n_train+n_dev]
    test = pairs[n_train+n_dev:]
    for name, data in [("train", train), ("dev", dev), ("test", test)]:
        with open(os.path.join(out_dir, f"{prefix}.{name}.sq"), "w", encoding="utf-8") as fs,              open(os.path.join(out_dir, f"{prefix}.{name}.en"), "w", encoding="utf-8") as ft:
            for s, t in data:
                fs.write(s + " ")
                ft.write(t + " ")

if __name__ == "__main__":
    in_files = [
        "data/raw/opus_sq_en.tsv",
        "data/raw/tatoeba_sq_en.tsv",
        # shtoni: ccaligned_sq_en.tsv, wikimatrix_sq_en.tsv, ...
    ]
    all_pairs = []
    for p in in_files:
        if os.path.exists(p):
            all_pairs.extend(list(read_parallel_tsv(p)))
    print("Pairs (raw):", len(all_pairs))
    pairs = filter_and_dedup(all_pairs, "sq", "en")
    print("Pairs (clean):", len(pairs))
    split_save(pairs, "data/processed", "sqen")
