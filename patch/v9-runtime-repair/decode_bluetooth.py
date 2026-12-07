from pathlib import Path
from zipfile import ZipFile
import hashlib,subprocess
r=Path(__file__).resolve().parent
p=r/'Bluetooth-v9.apk'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='4e46e43989bdb4605edaca69f6e726e1731a01f4f9abe6966fbcbd635bf033e7'
d=r/'bluetooth-original.dex'
with ZipFile(p) as z:
    assert [n for n in z.namelist() if n.endswith('.dex')]==['classes.dex']
    d.write_bytes(z.read('classes.dex'))
out=r/'bluetooth-smali'
assert not out.exists()
subprocess.run(['java','-Xmx4g','-cp',str(r)+';E:/工程/github/xiaoxin Oxygen/fixO/tools/apktool_3.0.3.jar','DexEdit','decode',str(d),str(out),str(p)],check=True)
print('Bluetooth DEX decoded')
