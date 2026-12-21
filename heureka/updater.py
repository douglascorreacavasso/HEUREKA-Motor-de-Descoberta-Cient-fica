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


def stage_update(db,installer,expected_sha256,destination):
    """Stage a verified installer plus database snapshot in a new directory.

    Deliberately does not execute the installer; the user reviews the official
    hash and closes HEUREKA before performing the upgrade.
    """
    import json,shutil
    from .recovery import backup
    checked=verify_installer(installer,expected_sha256)
    destination=Path(destination).resolve()
    destination.parent.mkdir(parents=True,exist_ok=True)
    if destination.exists():raise FileExistsError(destination)
    # Reserve the destination exclusively. Remove only our new directory on failure.
    destination.mkdir()
    try:
        staged=destination/'Instalar_Windows.exe'
        with Path(checked['path']).open('rb') as src,staged.open('xb') as dst:
            shutil.copyfileobj(src,dst)
        verify_installer(staged,checked['sha256'])
        snapshot=backup(db,destination/'antes-da-atualizacao.sqlite')
        info={'verified':True,'installer':str(staged),'sha256':checked['sha256'],
              'snapshot':snapshot,'status':'aguardando autorização e execução manual',
              'limitation':checked['limitation']}
        (destination/'update.json').write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf-8')
        return info
    except Exception:
        shutil.rmtree(destination);raise
