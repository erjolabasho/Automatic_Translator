# Automatic Trained Translator

This repository contains an Albanian-English translation pipeline with:
- a fine-tunable Transformer-based model,
- dataset preparation and cleaning,
- model training using Hugging Face Transformers,
- a FastAPI service for text and file translation,
- support for `.txt`, `.docx`, and `.pdf` file translation,
- a browser extension demo.

## What this application does

- Prepares parallel Albanian-English data from raw TSV sources.
- Cleans, filters, deduplicates, and splits data into training, validation, and test sets.
- Trains a sequence-to-sequence translation model using a pretrained Hugging Face checkpoint.
- Exposes a REST API for sentence translation and file translation downloads.
- Uses a glossary file for optional terminology consistency.

## How it works

1. **Data preparation**: `src/data/prepare_data.py` reads raw TSV files from `data/raw/`, keeps Albanian-English sentence pairs, filters invalid or long examples, and saves processed files under `data/processed/`.
2. **Optional SentencePiece**: `src/data/train_sentencepiece.py` builds a shared SentencePiece model from processed text files and saves it to `data/spm/`.
3. **Model training**: `src/models/train_hf.py` loads a pretrained translation model, tokenizes the prepared data, fine-tunes the model, and saves the resulting model to `models/sq-en`.
4. **API serving**: `src/api/serve_api.py` starts a FastAPI application with translation endpoints.
5. **File translation**: `src/docs/translate_docs.py` handles text extraction and translation for `.txt`, `.docx`, and `.pdf` uploads.

## Setup and run

### 1) Create the Python environment

```bash
python -m venv .venv
.\.venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
```

### 2) Add your raw training data

Place your parallel Albanian-English TSV files in `data/raw/`.
Each line must contain a source and target sentence separated by a tab:

```text
përshëndetje	hello
si jeni	how are you
```

Existing raw files include:
- `data/raw/opus_sq_en.tsv`
- `data/raw/tatoeba_sq_en.tsv`

You can add more files such as `ccaligned_sq_en.tsv` or `wikimatrix_sq_en.tsv`.

### 3) Prepare the processed dataset

```bash
python src/data/prepare_data.py
```

This will create cleaned files in `data/processed/` with the prefix `sqen`:
- `data/processed/sqen.train.sq`
- `data/processed/sqen.train.en`
- `data/processed/sqen.dev.sq`
- `data/processed/sqen.dev.en`
- `data/processed/sqen.test.sq`
- `data/processed/sqen.test.en`

### 4) (Optional) Train SentencePiece

If you want a shared SentencePiece vocabulary, run:

```bash
python src/data/train_sentencepiece.py
```

This creates `data/spm/spm_unigram_32k.model` and related files.

### 5) Train the model

```bash
python src/models/train_hf.py
```

The script uses `Helsinki-NLP/opus-mt-sq-en` as a base model, fine-tunes it on `data/processed/`, and saves the trained model under `models/sq-en`.

### 6) Evaluate BLEU

```bash
python src/eval/evaluate_bleu.py
```

Use this script to measure translation quality on the test set.

### 7) Run the API server

```bash
uvicorn src.api.serve_api:app --host 0.0.0.0 --port 8000
```

### 8) Use the API

#### Translate text

POST to `/translate` with JSON:

```json
{
  "text": "Përshëndetje, si je?",
  "beam": 5,
  "max_new_tokens": 128,
  "length_penalty": 1.0
}
```

Response:

```json
{
  "translation": "Hello, how are you?"
}
```

#### Translate a file and download it

POST to `/translate/file/download` with multipart file upload. The API returns the translated file as a download.

Example with `curl`:

```bash
curl -X POST "http://localhost:8000/translate/file/download" \
  -F "file=@C:/path/to/document.txt" \
  --output translated.txt
```

The endpoint supports `.txt`, `.docx`, and `.pdf` file uploads.

## Project structure

```text
automatic-translator/
├── README.md
├── requirements.txt
├── data/
│   ├── glossary/
│   ├── processed/
│   ├── raw/
│   └── test_manual/
├── demo/
│   └── extension/
├── docs/
├── models/
│   └── sq-en/
├── notebooks/
├── scripts/
└── src/
    ├── api/
    ├── data/
    ├── docs/
    ├── eval/
    ├── models/
    └── utils/
```

## Notes

- The current server metadata title is `Automatic Trained Translator`.
- The glossary file is optional and stored at `data/glossary/sq_en_glossary.tsv`.
- The main trained model is saved under `models/sq-en`.

## Optional: Docker

To build and run with Docker:

```bash
docker build -t automatic-translator .
docker run -p 8000:8000 automatic-translator
```

## Browser extension demo

Load `demo/extension/` in Chrome/Edge developer mode to use the extension.

