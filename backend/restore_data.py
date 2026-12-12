"""Restore the exact original review files for GitHub browser deployment."""
from pathlib import Path
import gzip, hashlib, shutil
DATA = Path(__file__).resolve().parent / "data"
EXPECTED = {'processed.json': '7afc833595a88c38a9d9127c7c5cf09610cbdb153b8b24970dd3ab36f05a3af1', 'uc_raw.sqlite': 'eb83da3f57e1d0eebf24146fe9877349e82222999f85aa059e3cb8b86b27a02b'}

def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

for name, expected in EXPECTED.items():
    target = DATA / name
    if target.exists() and digest(target) == expected:
        print(f"Verified {name}")
        continue
    archive = DATA / (name + ".gz")
    temp = DATA / (name + ".tmp")
    try:
        with gzip.open(archive, "rb") as src, temp.open("wb") as dst:
            shutil.copyfileobj(src, dst)
        if digest(temp) != expected:
            raise RuntimeError(f"Dataset checksum mismatch: {name}")
        temp.replace(target)
        print(f"Restored and verified {name}")
    finally:
        temp.unlink(missing_ok=True)
