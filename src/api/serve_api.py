import os, base64, sys
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))
from fastapi import FastAPI, UploadFile, File, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
# from utils.glossary import load_glossary, batch_apply
# from docs.translate_docs import translate_file_stream


import os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT not in sys.path:
    sys.path.append(ROOT)

try:
    from src.utils.glossary import load_glossary, batch_apply
except ModuleNotFoundError:
    from src.utils.glossary import load_glossary, batch_apply



app = FastAPI(title="Automatic Trained Translator", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

MODEL_DIR = os.getenv("MODEL_DIR", "models/sq-en")
GLOSSARY = os.getenv("GLOSSARY", "data/glossary/sq_en_glossary.tsv")

_tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
_model = AutoModelForSeq2SeqLM.from_pretrained(MODEL_DIR)
_gloss = load_glossary(GLOSSARY) if os.path.exists(GLOSSARY) else {}

class TranslateRequest(BaseModel):
    text: str
    beam: int = 5
    max_new_tokens: int = 128
    length_penalty: float = 1.0

@app.post("/translate")
def translate(req: TranslateRequest):
    inputs = _tokenizer([req.text], return_tensors="pt", padding=True, truncation=True)
    outputs = _model.generate(
        **inputs,
        num_beams=req.beam,
        max_new_tokens=req.max_new_tokens,
        length_penalty=req.length_penalty,
    )
    detok = _tokenizer.batch_decode(outputs, skip_special_tokens=True)
    if _gloss:
        detok = batch_apply(detok, _gloss)
    return {"translation": detok[0]}


@app.post("/translate/file/download")
async def translate_file_download(file: UploadFile = File(...)):
    try:
        content = await file.read()
        from src.docs.translate_docs import translate_file_stream
        b64, out_ext = translate_file_stream(content, file.filename)
        content_bytes = base64.b64decode(b64)
        media_types = {
            ".txt": "text/plain",
            ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            ".pdf": "application/pdf",
        }
        return Response(
            content=content_bytes,
            media_type=media_types.get(out_ext, "application/octet-stream"),
            headers={"Content-Disposition": f"attachment; filename=translated{out_ext}"},
        )
    except Exception as e:
        import traceback
        tb = traceback.format_exc()
        print(tb, file=sys.stderr)
        return {"error": "internal_server_error", "detail": str(e), "traceback": tb}
