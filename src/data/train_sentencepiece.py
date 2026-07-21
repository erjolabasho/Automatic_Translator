import sentencepiece as spm
import os

if __name__ == "__main__":
    os.makedirs("data/spm", exist_ok=True)
    input_text = "data/processed/spm_corpus.txt"
    with open(input_text, "w", encoding="utf-8") as out:
        for split in ["train", "dev", "test"]:
            for lang in ["sq", "en"]:
                p = f"data/processed/sqen.{split}.{lang}"
                if os.path.exists(p):
                    with open(p, "r", encoding="utf-8") as f:
                        for line in f:
                            out.write(line)
    spm.SentencePieceTrainer.Train(
        input=input_text,
        model_prefix="data/spm/spm_unigram_32k",
        vocab_size=32000,
        model_type="unigram",
        character_coverage=1.0,
        input_sentence_size=2000000,
        shuffle_input_sentence=True,
    )
    print("SPM model created at data/spm/")
