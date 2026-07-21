
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.append(ROOT)

from src.models.infer_hf import TranslatorHF

translator = TranslatorHF("models/sq-en", beam=6, len_pen=1.1, max_new_tokens=128)

with open("data/test_manual/manual_test.tsv", "r", encoding="utf-8") as f:
    lines = [l.strip() for l in f if l.strip()]

for row in lines:
    sq, ref = row.split("\t")
    hyp = translator.translate(sq)[0]
    print("SQ :", sq)
    print("REF:", ref)
    print("HYP:", hyp)
    print("-" * 60)
