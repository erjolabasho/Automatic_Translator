# Arkitektura e sistemit

```
flowchart LR
A[Datasets (OPUS, Tatoeba, CCAligned, WikiMatrix)] --> B[Preprocessing & Cleaning]
B --> C[SentencePiece BPE (shared vocab)]
C --> D[Fine-tuning Model (HF / OpenNMT)]
D --> E[Model Artifacts (models/, tokenizer/)]
E --> F[FastAPI Service (GPU/CPU)]
F --> G[REST API /translate, /translate/file]
G --> H[Browser Extension]
G --> I[CLI & Batch Translation]
D --> J[Evaluation (BLEU + Human Eval)]
J --> K[Reports & Docs]
F --> L[(Terminology Glossary)]
```
