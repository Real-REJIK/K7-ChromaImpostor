import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
editions = (
    'K7_ChromaImpostor_0.30.0_beta',
    'K7_ChromaImpostor_0.30.0_beta_NoAmbient',
)
expected = [root / (name + suffix)
            for name in editions for suffix in ('.py', '.pyw')]
missing = [p.name for p in expected if not p.is_file()]
if missing:
    found = sorted(p.name for p in root.glob('K7_ChromaImpostor_*.py*'))
    sys.exit('Missing current release files: ' + ', '.join(missing)
             + '\nFound: ' + (', '.join(found) or '(none)'))

legacy = sorted(p.name for p in root.glob('K7_ChromaImpostor_*.pyw')
                if p not in expected)
if legacy:
    print('Ignoring other releases: ' + ', '.join(legacy), flush=True)

for name in editions:
    py = root / (name + '.py')
    pyw = root / (name + '.pyw')
    if py.read_bytes() != pyw.read_bytes():
        sys.exit(f'Mismatched copies: {py.name} and {pyw.name}')
    for script in (py, pyw):
        print(f'Testing {script.name}', flush=True)
        subprocess.run([sys.executable, str(script), '--self-test'],
                       check=True, timeout=60)
