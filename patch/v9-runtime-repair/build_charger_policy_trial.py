"""Reversible v9 off-mode watcher permissions, without replacing charger code."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
r=Path(__file__).resolve().parent
entries={
 'module.prop':b'id=fixo_v9_charger_runtime_trial\nname=FixO v9 charger native runtime policy test\nversion=0.1-test\nversionCode=1\nauthor=MossBack360\ndescription=Charger-domain DRM fd and kernel event access; ROM binaries unchanged.\n',
 'sepolicy.rule':b'allow charger charger process ptrace\nallow charger charger capability sys_ptrace\nallow charger charger capability2 syslog\nallow charger kernel system syslog_read\n',
 'customize.sh':b'''#!/system/bin/sh
actual=$(sha256sum /system/bin/charger); actual=${actual%% *}
[ "$actual" = c09e85b757f2fda950caa2101020bce24fa8f922b3a40b90811fd0d11efadb2a ] || abort 'Unexpected charger baseline'
actual=$(sha256sum /system/bin/charger_drm_blank); actual=${actual%% *}
[ "$actual" = 8c36c4469332508b3c5e99381d6380b8ed4c33f5e7db70703f7e697c47070bc8 ] || abort 'Unexpected DRM helper baseline'
''',
}
p=r/'fixo-v9-charger-native-policy-v0.1-test.zip'
assert not p.exists()
with ZipFile(p,'w',ZIP_DEFLATED) as z:
    for n,b in entries.items():
        assert '\\' not in n
        z.writestr(n,b)
with ZipFile(p) as z: assert z.testzip() is None and set(z.namelist())==set(entries)
print(hashlib.sha256(p.read_bytes()).hexdigest())
