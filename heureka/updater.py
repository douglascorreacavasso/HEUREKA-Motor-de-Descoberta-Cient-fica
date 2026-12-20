"""Verify a user-selected update package; never execute an unverified download."""
import re
from pathlib import Path
from .recovery import sha256

def verify_installer(path,expected_sha256):
    path=Path(path)
    if path.suffix.lower()!='.exe' or not path.is_file() or not re.fullmatch('[0-9a-fA-F]{64}',expected_sha256):
        raise ValueError('Informe instalador EXE e SHA-256 oficial de 64 dígitos')
    actual=sha256(path)
    if actual!=expected_sha256.lower():raise ValueError('Hash do instalador divergente; não executar')
    return {'verified':True,'path':str(path.resolve()),'sha256':actual,'limitation':'Verificação de integridade, não assinatura digital. Compare com hash publicado no canal oficial.'}
