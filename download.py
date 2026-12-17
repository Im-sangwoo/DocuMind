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
