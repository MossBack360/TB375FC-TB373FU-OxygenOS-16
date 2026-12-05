from copy import copy
from pathlib import Path
from zipfile import ZipFile
import hashlib

root = Path(r'C:\Users\GY\Documents\GitHub\temp')
base = root / 'oplus-framework-v7.jar'
built = root / 'oplus-framework-v7-rebuilt.jar'
target = root / 'oplus-framework-multiapp-fixed.jar'
with ZipFile(base) as source, ZipFile(built) as patched, ZipFile(target, 'w') as result:
    assert source.namelist() == ['META-INF/MANIFEST.MF', 'classes.dex', 'classes2.dex']
    new_dex = patched.read('classes.dex')
    assert new_dex != source.read('classes.dex')
    for info in source.infolist():
        result.writestr(copy(info), new_dex if info.filename == 'classes.dex' else source.read(info))
with ZipFile(base) as source, ZipFile(target) as patched:
    print([(name, hashlib.sha256(patched.read(name)).hexdigest()[:16]) for name in patched.namelist() if source.read(name) != patched.read(name)])
print(target, hashlib.sha256(target.read_bytes()).hexdigest())
