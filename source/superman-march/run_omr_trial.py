"""Run the pinned, workspace-local Audiveris on selected source PDF pages.

Outputs are UNCHECKED recognition candidates, never production score data.
The original PDF is read directly; no replacement PDF or system install is made.
"""
from pathlib import Path
import argparse
import hashlib
import json
import os
import subprocess
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PDF = HERE / 'reference/superman-march-score-and-parts.pdf'
PDF_HASH = 'aa18a134a84b3b63b5fa2a129a1b7aa0472452593c6b8360360f2d872e48d052'
DMG_HASH = '17491af8b6d40153b031dd1f0815e37213f0999ef23f10586af46706e59b2eb6'
OCR_HASH = 'daa0c97d651c19fba3b25e81317cd697e9908c8208090c94c3905381c23fc047'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pages', required=True, help='One-based PDF page or range, e.g. 71-73')
    parser.add_argument('--dpi', type=int, choices=[300, 450, 600], default=300)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    import re
    if not re.fullmatch(r'\d+(?:-\d+)?', args.pages):
        raise ValueError('Supply one PDF page or a continuous page range')
    pages = [int(x) for x in args.pages.split('-')]
    if not 1 <= pages[0] <= pages[-1] <= 143:
        raise ValueError('Source has 143 pages')
    output = args.output.resolve()
    scratch = (ROOT / 'scratch').resolve()
    if not output.is_relative_to(scratch) or output == scratch:
        raise ValueError('Output must be a new directory under scratch/')
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise ValueError('Use a new or empty output directory')
    omr = scratch / 'superman-omr'
    app = omr / 'tools/Audiveris.app/Contents'
    for path, digest in [(PDF, PDF_HASH), (omr / 'tools/Audiveris-5.11.0-macosx-arm64.dmg', DMG_HASH),
                         (omr / 'tessdata/eng.traineddata', OCR_HASH)]:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(f'Pinned input changed: {path}')
    output.mkdir(parents=True, exist_ok=True)
    for name in ['tmp', 'cache']:
        (omr / name).mkdir(exist_ok=True)
    command = [str(app / 'runtime/Contents/Home/bin/java'), '-Djava.awt.headless=true',
               f'-Djava.io.tmpdir={omr / "tmp"}', f'-Dorg.bytedeco.javacpp.cachedir={omr / "cache"}',
               '-XX:ActiveProcessorCount=2', '-Xmx2G',
               '--add-exports=java.desktop/sun.awt.image=ALL-UNNAMED',
               '--enable-native-access=ALL-UNNAMED', '-Dfile.encoding=UTF-8',
               '-cp', str(app / 'app/*'), 'Audiveris', '-batch', '-transcribe', '-export', '-save', '-swap',
               '-constant', 'org.audiveris.omr.sheet.ProcessingSwitches.lyrics=false',
               '-constant', f'org.audiveris.omr.image.ImageLoading.pdfResolution={args.dpi}',
               '-output', str(output), '-sheets', args.pages, '--', str(PDF)]
    env = dict(os.environ, TESSDATA_PREFIX=str(omr / 'tessdata'))
    start = time.monotonic()
    with (output / 'console.log').open('w') as log:
        result = subprocess.run(command, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
    report = dict(status='unchecked-recognition-candidate' if result.returncode == 0 else 'recognition-failed',
                  exitCode=result.returncode, elapsedSeconds=round(time.monotonic()-start, 2),
                  sourceSha256=PDF_HASH, sourcePages=args.pages, dpi=args.dpi,
                  command=command, note='Successful export is not a score-correctness check.')
    (output / 'run.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))
    raise SystemExit(result.returncode)


if __name__ == '__main__':
    main()
