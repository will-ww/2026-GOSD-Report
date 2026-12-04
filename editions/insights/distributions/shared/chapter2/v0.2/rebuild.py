"""Rebuild the approved section from either fingerprinted external input."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

import fitz

ROOT = Path(__file__).resolve().parent
TRAILER_ID = "[<C283C3A8C39CC384C2BE12C393C29A00><F988FA289FB9F349E0F53CD8E09904DA>]"


def sha256(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    manifest = json.loads((ROOT / "manifest.json").read_text())
    fingerprint = manifest["external_input"]
    supplied = sha256(args.base)
    if supplied not in (fingerprint["SHA256"], fingerprint["分章提取SHA256"]):
        parser.error("底稿指纹与所登记的全文和分章均不匹配")
    with tempfile.TemporaryDirectory() as temp:
        source = Path(temp) / "source"
        shutil.copytree(ROOT / "source", source)
        excerpt = source / "inputs" / "COSSI_v1.7_ch2.pdf"
        excerpt.parent.mkdir()
        if supplied == fingerprint["SHA256"]:
            with fitz.open(args.base) as book, fitz.open() as section:
                section.insert_pdf(book, from_page=36, to_page=57, links=False)
                section.xref_set_key(-1, "ID", TRAILER_ID)
                section.save(excerpt, garbage=4, deflate=True, no_new_id=True)
        else:
            shutil.copyfile(args.base, excerpt)
        if sha256(excerpt) != fingerprint["分章提取SHA256"]:
            raise ValueError("分章底稿指纹不匹配，请使用 PyMuPDF 1.26.6")
        subprocess.run([sys.executable, "build.py"], cwd=source, check=True)
        pdf = next((source / "output").glob("*.pdf"))
        proof = source / "output/print-verification.json"
        subprocess.run([sys.executable, "verify.py", str(pdf), "--out", str(proof)], cwd=source, check=True)
        args.output.mkdir(parents=True, exist_ok=True)
        for file in (pdf, proof):
            shutil.copy2(file, args.output / file.name)


if __name__ == "__main__":
    main()
