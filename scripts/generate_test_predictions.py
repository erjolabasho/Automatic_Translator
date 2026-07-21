# --- path shim so "src" is importable when running this file directly ---
import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.append(ROOT)
# ------------------------------------------------------------------------

from src.models.infer_hf import TranslatorHF


# 1. Load test sentences (Albanian)
with open("data/processed/sqen.test.sq", "r", encoding="utf-8") as f:
    src_sentences = [line.strip() for line in f if line.strip()]

# 2. Load trained model
translator = TranslatorHF(
    model_dir="models/sq-en",
    beam=6,
    len_pen=1.1,
    max_new_tokens=128
)

# 3. Translate in batches
translations = []
batch_size = 32

for i in range(0, len(src_sentences), batch_size):
    batch = src_sentences[i:i + batch_size]
    translated_batch = translator.translate(batch)
    translations.extend(translated_batch)

# 4. Save predictions
with open("preds.txt", "w", encoding="utf-8") as f:
    for line in translations:
        f.write(line + "\n")

print("✅ Test predictions saved to preds.txt")
