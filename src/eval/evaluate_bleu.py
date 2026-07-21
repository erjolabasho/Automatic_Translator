
import sacrebleu

def read_lines(p):
    with open(p, "r", encoding="utf-8") as f:
        return [l.strip() for l in f]

if __name__ == "__main__":
    refs = read_lines("data/processed/sqen.test.en")
    hyps = read_lines("preds.txt")

    # Basic sanity-checks to avoid silent mistakes
    if len(hyps) != len(refs):
        raise ValueError(f"Length mismatch: preds={len(hyps)} vs refs={len(refs)}. "
                         "Make sure you translated the *same* test set order.")
    if len(hyps) == 0:
        raise ValueError("Empty preds.txt. Generate predictions first.")

    # Compute BLEU
    bleu = sacrebleu.corpus_bleu(hyps, [refs])
    print(f"BLEU: {bleu.score:.2f}")
