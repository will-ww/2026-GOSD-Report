"""Recreate the approved chapter opener strip from the original COSSI Chinese book."""
import argparse
import hashlib
import json
from pathlib import Path

import fitz

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('original', type=Path, help='COSSI 中文 v1.7 全书 PDF')
    args = parser.parse_args()
    expected = json.loads((ROOT/'evidence/sources.json').read_text())[0]['sha256']
    if hashlib.sha256(args.original.read_bytes()).hexdigest() != expected:
        parser.error('底稿指纹与 COSSI 中文 v1.7 不符')
    with fitz.open(args.original) as original, fitz.open() as opener:
        opener.insert_pdf(original, from_page=82, to_page=82, links=False)
        page = opener[0]
        rect = fitz.Rect(0, 0, page.rect.width, 77 * 72 / 25.4)
        page.clip_to_rect(rect)
        page.set_cropbox(rect)
        page.clean_contents()
        opener.save(ROOT/'assets/chapter-header.pdf', garbage=4, deflate=True, no_new_id=True)


if __name__ == '__main__':
    main()
