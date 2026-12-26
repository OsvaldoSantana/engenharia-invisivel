"""Baixa a voz Piper pt_BR faber medium para models/piper/ e confere o SHA-256.
Uso: python scripts/baixar_voz.py  (Windows: .\\.venv\\Scripts\\python.exe scripts\\baixar_voz.py)
"""
import hashlib
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'src'))
from ei.audiovisual import PIPER_MODEL_SHA256, PIPER_CONFIG_SHA256  # noqa: E402

REVISAO = '6992629d6fdfcf57cbf19cae34e747a532a390f6'      # versão imutável; licença em docs/licencas
BASE = f'https://huggingface.co/rhasspy/piper-voices/resolve/{REVISAO}/pt/pt_BR/faber/medium/'
DEST = ROOT / 'models' / 'piper'
FILES = {'pt_BR-faber-medium.onnx': PIPER_MODEL_SHA256, 'pt_BR-faber-medium.onnx.json': PIPER_CONFIG_SHA256}


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for block in iter(lambda: f.read(1 << 20), b''):
            h.update(block)
    return h.hexdigest()


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    for name, expected in FILES.items():
        path = DEST / name
        if path.is_file() and sha(path) == expected:
            print('ok (já existe):', name); continue
        tmp = path.with_suffix(path.suffix + '.partial')
        urllib.request.urlretrieve(BASE + name, tmp)
        got = sha(tmp)
        if got != expected:
            tmp.unlink()
            sys.exit(f'hash diferente em {name}: {got}')
        tmp.replace(path); print('baixado:', name)


if __name__ == '__main__':
    main()
