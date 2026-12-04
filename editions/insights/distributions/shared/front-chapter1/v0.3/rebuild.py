"""Rebuild the approved Chinese front matter and Chapter 1 using locally supplied print assets."""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import fitz

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent.parent
REPO = SHARED.parents[3]
MM = 72 / 25.4
FOCUS = 'GOSD_2026_封面至第一章_清洁印刷版_v0.3.pdf'
PROOF = 'GOSD_2026_关键图件_原尺寸彩色与灰度校样_v0.3.pdf'


def check_file(path, sha256):
    with path.open('rb') as stream:
        actual = hashlib.file_digest(stream, 'sha256').hexdigest()
    if actual != sha256:
        raise ValueError(f'{path.name} SHA-256: expected {sha256}, found {actual}')


def prepare_artwork(assets, base_path, media):
    assets.mkdir()
    for item in media:
        check_file(item['path'], item['sha256'])
        shutil.copyfile(item['path'], assets / item['filename'])

    with fitz.open(base_path) as base:
        with fitz.open() as excerpt:
            excerpt.insert_pdf(base, from_page=0, to_page=35)
            excerpt.save(assets / 'baseline-front.pdf', garbage=4, deflate=True)
        page = base[8]
        strip = fitz.Rect(0, 275.95*MM, page.rect.width, 282.45*MM)
        page.get_pixmap(matrix=fitz.Matrix(2.4, 2.4), clip=strip, alpha=False).save(assets / 'front-wave.png')
        with fitz.open() as figure:
            figure.insert_pdf(base, from_page=29, to_page=29, links=False)
            page = figure[0]
            page.set_cropbox(fitz.Rect([v*MM for v in (10.75, 111.2, 191.25, 162)]))
            page.clean_contents()
            figure.save(assets / 'public-capability-original.pdf', garbage=4, deflate=True)

    with fitz.open(assets / 'ai-original.png') as image, fitz.open('pdf', image.convert_to_pdf()) as wrapped:
        box = wrapped[0].rect
        cut = fitz.Rect(0, box.height*0.423, box.width, box.height*0.781)
        with fitz.open() as result:
            page = result.new_page(width=cut.width, height=cut.height)
            page.show_pdf_page(page.rect, wrapped, 0, clip=cut)
            result.save(assets / 'ai-ring.pdf', garbage=4, deflate=True)

    brand = REPO / 'brand/osdgs/identity/v0.1/assets'
    svgs = {f'D{i:02}': brand / f'icons/D{i:02}-color.svg' for i in range(1, 11)}
    svgs['osdgs-symbol-compact'] = brand / 'master/osdgs-symbol-compact.svg'
    for name, source in svgs.items():
        subprocess.run(['inkscape', str(source), '--export-type=pdf',
                        f'--export-filename={assets / (name + ".pdf")}'], check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base', required=True, type=Path, help='COSSI zh-CN v1.7')
    parser.add_argument('--pilot', type=Path, help='3.4 and 4.1 v0.3; enables the complete companion and navigation checks')
    parser.add_argument('--media-dir', required=True, type=Path, help='directory containing the two original poster images')
    parser.add_argument('--output', type=Path, default=HERE / 'output')
    args = parser.parse_args()
    manifest = json.loads((HERE / 'manifest.json').read_text(encoding='utf-8'))
    inputs = json.loads((HERE / 'source/evidence/inputs.json').read_text(encoding='utf-8'))
    base = args.base.resolve()
    check_file(base, inputs['底稿']['SHA256'])
    command = ['build.py', '--base', str(base)]
    if args.pilot:
        pilot = args.pilot.resolve()
        check_file(pilot, inputs['已评审小节']['SHA256'])
        command.extend(['--pilot', str(pilot)])

    with tempfile.TemporaryDirectory(prefix='gosd-front-ch1-') as directory:
        stage = Path(directory) / 'source'
        shutil.copytree(HERE / 'source', stage, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
        annual = SHARED / 'annual-changes/v1/shared/chart-data.json'
        check_file(annual, manifest['annual_data_sha256'])
        shutil.copyfile(annual, stage / 'evidence/annual-comparison.json')
        media = [dict(item, path=args.media_dir / item['filename']) for item in manifest['external_media']]
        prepare_artwork(stage / 'assets', base, media)
        subprocess.run([sys.executable, *command], cwd=stage, check=True)
        out = stage / 'output'
        subprocess.run([sys.executable, 'press_sheet.py', str(out / FOCUS), str(out / PROOF)], cwd=stage, check=True)
        if args.pilot:
            subprocess.run([sys.executable, 'verify.py', '--base', str(base), '--pilot', str(pilot),
                            '--report', str(out / 'validation.json')], cwd=stage, check=True)
        args.output.mkdir(parents=True, exist_ok=True)
        for file in sorted(out.iterdir()):
            shutil.copy2(file, args.output / file.name)
            print(args.output / file.name)


if __name__ == '__main__':
    main()
