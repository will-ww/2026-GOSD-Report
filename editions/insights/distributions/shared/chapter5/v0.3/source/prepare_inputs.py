"""Restore build inputs from the exact reviewed files; no external upload is needed."""
import argparse
import gzip
import hashlib
import io
import json
import zipfile
from pathlib import Path
import fitz
from PIL import Image

ROOT = Path(__file__).resolve().parent
registry = json.loads((ROOT / "evidence/external-inputs.json").read_text())

def checked(data, expected):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError("Input fingerprint differs from the reviewed file")
    return data

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("baseline", type=Path, help="Approved COSSI zh-CN v1.7 PDF")
    parser.add_argument("--approved-bundle", type=Path, help="Restore the three original logos for redrawing charts")
    args = parser.parse_args()
    baseline = checked(args.baseline.read_bytes(), registry["baseline"]["sha256"])
    with fitz.open(stream=baseline, filetype="pdf") as document:
        page = document[registry["baseline"]["physical_page"] - 1]
        ref = max(page.get_images(), key=lambda item: item[2] * item[3])[0]
        image = Image.open(io.BytesIO(document.extract_image(ref)["image"])).convert("RGB")
        buffer = io.BytesIO()
        image.save(buffer, "JPEG", quality=94, subsampling=0, optimize=True)
    name = "assets/chapter-background.jpg"
    (ROOT / name).write_bytes(checked(buffer.getvalue(), registry["reconstructed"][name]))
    for stem in ("network-nodes", "network-edges"):
        raw = ROOT / "data" / (stem + ".csv")
        raw.with_suffix(".csv.gz").write_bytes(gzip.compress(raw.read_bytes(), compresslevel=9, mtime=0))
    if args.approved_bundle:
        source = checked(args.approved_bundle.read_bytes(), registry["approved_bundle"]["sha256"])
        with zipfile.ZipFile(io.BytesIO(source)) as zipped:
            for name, expected in registry["reconstructed"].items():
                if name != "assets/chapter-background.jpg":
                    (ROOT / name).write_bytes(checked(zipped.read(name), expected))
if __name__ == "__main__":
    main()
