import io, base64, os
from typing import List
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from src.utils.chunking import chunk_texts
from src.utils.glossary import load_glossary, batch_apply
from pdfminer.high_level import extract_text
from docx import Document

MODEL_DIR = os.getenv("MODEL_DIR", "models/sq-en")
_tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
_model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_DIR)
_gloss = load_glossary("data/glossary/sq_en_glossary.tsv") if os.path.exists("data/glossary/sq_en_glossary.tsv") else {}


def translate_chunks(chunks: List[str]) -> List[str]:
    inputs = _tokenizer(chunks, return_tensors="pt", padding=True, truncation=True)
    outputs = _model.generate(**inputs, num_beams=5, max_new_tokens=256)
    detok = _tokenizer.batch_decode(outputs, skip_special_tokens=True)
    if _gloss:
        detok = batch_apply(detok, _gloss)
    return detok


def translate_file_stream(content: bytes, filename: str):
    name, ext = os.path.splitext(filename.lower())
    if ext == ".txt":
        text = content.decode("utf-8", errors="ignore")
        chunks = chunk_texts(text, 400)
        translated = translate_chunks(chunks)
        out = "\n".join(translated).encode("utf-8")
        return base64.b64encode(out).decode("utf-8"), ".txt"
    elif ext == ".docx":
        bio = io.BytesIO(content)
        doc = Document(bio)
        paras = [p.text for p in doc.paragraphs]
        chunks = chunk_texts("\n".join(paras), 400)
        translated = translate_chunks(chunks)
        new_doc = Document()
        for para in "\n".join(translated).split("\n"):
            new_doc.add_paragraph(para)
        out_bytes = io.BytesIO()
        new_doc.save(out_bytes)
        return base64.b64encode(out_bytes.getvalue()).decode("utf-8"), ".docx"
    elif ext == ".pdf":
        bio = io.BytesIO(content)
        text = extract_text(bio)
        chunks = chunk_texts(text, 400)
        translated = translate_chunks(chunks)
        out = "\n".join(translated).encode("utf-8")
        return base64.b64encode(out).decode("utf-8"), ".txt"
    else:
        text = content.decode("utf-8", errors="ignore")
        chunks = chunk_texts(text, 400)
        translated = translate_chunks(chunks)
        out = "\n".join(translated).encode("utf-8")
        return base64.b64encode(out).decode("utf-8"), ".txt"
