import re

def normalize_punctuation(s: str) -> str:
    s = s.replace("“", '"').replace("”", '"').replace("’", "'")
    s = s.replace("–", "-").replace("—", "-")
    s = re.sub(r"\s+", " ", s).strip()
    return s

def too_long_or_ratio_bad(src: str, tgt: str, max_len=256, ratio=3.0) -> bool:
    sl, tl = len(src.split()), len(tgt.split())
    if sl == 0 or tl == 0:
        return True
    if sl > max_len or tl > max_len:
        return True
    r = max(sl, tl) / max(1, min(sl, tl))
    return r > ratio

def clean_pair(src: str, tgt: str):
    src = normalize_punctuation(src)
    tgt = normalize_punctuation(tgt)
    return src, tgt
