import subprocess
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
scripts = sorted(root.glob('K7_ChromaImpostor_*.pyw'))
assert {p.name for p in scripts} == {'K7_ChromaImpostor_0.30.0_beta.pyw', 'K7_ChromaImpostor_0.30.0_beta_NoAmbient.pyw'}, 'Missing or unexpected edition'
for pyw in scripts:
    py = pyw.with_suffix('.py')
    # Author metadata and application code must match between editions of each entry point.
    assert py.read_bytes() == pyw.read_bytes(), f'Mismatched copies: {py.name}'
    for script in (py, pyw):
        print(f'Testing {script.name}', flush=True)
        subprocess.run([sys.executable, str(script), '--self-test'], check=True, timeout=60)
