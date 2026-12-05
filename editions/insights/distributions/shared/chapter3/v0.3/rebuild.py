"""Rebuild the approved chapter from two fingerprinted sources."""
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


def digest(file):
    with file.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def restore(file, record, target):
    fingerprint = digest(file)
    if fingerprint == record['SHA256']:
        shutil.copyfile(file, target)
        return
    if fingerprint != record['原件SHA256']:
        raise ValueError(f"输入指纹未登记：{file.name}")
    first, last = record['提取物理页']
    with fitz.open(file) as original, fitz.open() as excerpt:
        excerpt.insert_pdf(original, from_page=first - 1, to_page=last - 1, links=False)
        excerpt.save(target, garbage=4, deflate=True, no_new_id=True)
    if digest(target) != record['SHA256']:
        raise ValueError(f"提取后指纹不符：{target.name}，请使用 PyMuPDF 1.26.6")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('base', 'pilot', 'output'):
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    records = json.loads((ROOT / 'manifest.json').read_text())['external_inputs']
    with tempfile.TemporaryDirectory() as temp:
        source = Path(temp) / 'source'
        shutil.copytree(ROOT / 'source', source)
        inputs = source / 'inputs'
        inputs.mkdir()
        for file, record in zip((args.base, args.pilot), records, strict=True):
            restore(file, record, inputs / record['输入'])
        for script in ('derive_annual.py', 'build.py'):
            subprocess.run([sys.executable, script], cwd=source, check=True)
        book = next((source / 'output').glob('*.pdf'))
        proof = source / 'output/print-verification.json'
        subprocess.run([sys.executable, 'verify.py', str(book), '--out', str(proof)], cwd=source, check=True)
        args.output.mkdir(parents=True, exist_ok=True)
        for file in (book, proof):
            shutil.copy2(file, args.output / file.name)


if __name__ == '__main__':
    main()
