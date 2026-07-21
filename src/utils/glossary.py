
import re

def load_glossary(path: str) -> dict:
    """Lexon TSV: 'sq<TAB>en' dhe kthen një hartë {sq: en}."""
    mapping = {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")  # <- mbyllje korrekte e thonjëzave
                if not line:
                    continue
                parts = line.split("\t")
                if len(parts) >= 2:
                    sq = parts[0].strip()
                    en = parts[1].strip()
                    if sq and en:
                        mapping[sq] = en
    except FileNotFoundError:
        # Glossary opsional: nëse mungon, kthe një map bosh
        pass
    return mapping

def apply_glossary(text: str, mapping: dict) -> str:
    """Zbaton zëvendësime me kufij fjalësh për termat e glosarit."""
    for src, tgt in mapping.items():
        pattern = r"\b" + re.escape(src) + r"\b"
        text = re.sub(pattern, tgt, text)
    return text

def batch_apply(texts, mapping: dict):
    """Zbaton glosarin në listë tekstesh."""
    return [apply_glossary(t, mapping) for t in texts]
