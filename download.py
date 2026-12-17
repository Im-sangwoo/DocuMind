import hashlib
import urllib.request
from pathlib import Path

root = Path(__file__).resolve().parent / "models"
root.mkdir(exist_ok=True)
base = "https://huggingface.co/Xenova/paraphrase-multilingual-MiniLM-L12-v2/resolve/main/"
for name, expected in [
    ("onnx/model_quantized.onnx", "66FC00F5F29AFCAFF34092E1BDD20008CA3918265A82FB9695A551E510CC4EBC"),
    ("tokenizer.json", "B60B6B43406A48BF3638526314F3D232D97058BC93472FF2DE930D43686FA441")]:
    dest = root / Path(name).name
    def valid(path):
        with path.open("rb") as f:
            return hashlib.file_digest(f, "sha256").hexdigest().upper() == expected
    if dest.exists() and valid(dest):
        continue
    temp = dest.with_suffix(".part")
    urllib.request.urlretrieve(base + name, temp)
    if not valid(temp):
        raise RuntimeError("Model checksum mismatch: " + name)
    temp.replace(dest)

for lang, expected in [
    ("kor", "6B85E11D9BBF07863B97B3523B1B112844C43E713DF8B66418A081FD1060B3B2"),
    ("eng", "7D4322BD2A7749724879683FC3912CB542F19906C83BCC1A52132556427170B2"),
]:
    dest = root / (lang + ".traineddata")
    if dest.exists() and valid(dest):
        continue
    temp = dest.with_suffix(".part")
    urllib.request.urlretrieve(
        "https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/" + dest.name, temp)
    if not valid(temp):
        raise RuntimeError("OCR checksum mismatch: " + lang)
    temp.replace(dest)
