"""Export the editable chart plates to embedded-font PDF for XeLaTeX."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess
from pairing import FIGROOT, prepare_figures

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / 'assets'


def export(file):
    target = ASSETS / (file.stem + '.pdf')
    if target.is_file() and target.stat().st_mtime_ns >= file.stat().st_mtime_ns:
        return
    subprocess.run(['inkscape', str(file), '--export-type=pdf', '--export-filename=' + str(target)],
                   check=True, capture_output=True)


def prepare():
    prepare_figures()
    files = sorted(FIGROOT.glob('*.svg')) + list(ASSETS.glob('*.svg'))
    with ThreadPoolExecutor(max_workers=3) as pool:
        list(pool.map(export, files))


if __name__ == '__main__':
    prepare()
