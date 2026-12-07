"""Postboot Bluetooth PBAP-only code trial; no early package-scan replacement."""
from pathlib import Path
import sys,struct,hashlib,json
from zipfile import ZipFile,ZIP_DEFLATED
r=Path(__file__).resolve().parent
sys.path.insert(0,r'E:/工程/github/xiaoxin Oxygen/fixO/patch')
from build_global_polish import aligned_copy
def sha(b): return hashlib.sha256(b).hexdigest()
p=r/'Bluetooth-v9.apk'; expected='4e46e43989bdb4605edaca69f6e726e1731a01f4f9abe6966fbcbd635bf033e7'
raw=p.read_bytes(); assert sha(raw)==expected
dex=(r/'bluetooth-pbap-refresh.dex').read_bytes()
out=r/'Bluetooth-v9-pbap-refresh-test.apk'; assert not out.exists()
with ZipFile(p) as z: aligned_copy(z,out,{'classes.dex':dex})
e=raw.rfind(b'PK\x05\x06'); cd=struct.unpack_from('<I',raw,e+16)[0]
assert raw[cd-16:cd]==b'APK Sig Block 42'
sz=struct.unpack_from('<Q',raw,cd-24)[0]; block=raw[cd-sz-8:cd]
b=out.read_bytes(); e=b.rfind(b'PK\x05\x06'); cd=struct.unpack_from('<I',b,e+16)[0]
b=bytearray(b[:cd]+block+b[cd:]); struct.pack_into('<I',b,e+len(block)+16,cd+len(block)); out.write_bytes(b)
with ZipFile(p) as a,ZipFile(out) as z:
    assert a.namelist()==z.namelist() and z.testzip() is None
    assert [n for n in a.namelist() if a.read(n)!=z.read(n)]==['classes.dex']
result=sha(out.read_bytes())
service=f'''#!/system/bin/sh
MODDIR=${{0%/*}}
if [ "$1" != --apply ]; then
    until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
    sleep 10
    exec su -mm -c "sh '$MODDIR/service.sh' --apply" >"$MODDIR/runtime.log" 2>&1
fi
target=/system/app/Bluetooth/Bluetooth.apk
actual=$(sha256sum "$target"); actual=${{actual%% *}}
[ "$actual" = {result} ] && exit 0
[ "$actual" = {expected} ] || {{ echo base-mismatch; exit 1; }}
svc bluetooth disable
sleep 3
chmod 0644 "$MODDIR/payload/Bluetooth.apk" || exit 1
chcon u:object_r:system_file:s0 "$MODDIR/payload/Bluetooth.apk" || exit 1
mount --bind "$MODDIR/payload/Bluetooth.apk" "$target" || {{ svc bluetooth enable; exit 1; }}
actual=$(sha256sum "$target"); actual=${{actual%% *}}
[ "$actual" = {result} ] || {{ umount -l "$target"; svc bluetooth enable; exit 1; }}
pids=$(pidof com.android.bluetooth)
[ -z "$pids" ] || kill $pids
setprop bluetooth.profile.pbap.client.enabled true
setprop bluetooth.profile.pbap.iphone 0
sleep 2
svc bluetooth enable
echo pbap-refresh-overlay=ok
sha256sum "$target"
'''.encode()
entries={'module.prop':b'id=fixo_v9_pbap_client\nname=FixO v9 iPhone PBAP refresh test\nversion=0.2-test\nversionCode=2\nauthor=MossBack360\ndescription=PBAP client properties and account-scoped refresh cleanup; no HFP audio changes.\n','system.prop':b'bluetooth.profile.pbap.client.enabled=true\nbluetooth.profile.pbap.iphone=0\n','service.sh':service,'payload/Bluetooth.apk':out.read_bytes()}
dest=r/'fixo-v9-pbap-refresh-v0.2-test.zip'; assert not dest.exists()
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
    for n,data in entries.items():
        assert '\\' not in n
        z.writestr(n,data)
with ZipFile(dest) as z: assert z.testzip() is None and set(z.namelist())==set(entries)
m={'base_apk':expected,'result_apk':result,'dex_sha256':sha(dex),'zip_sha256':sha(dest.read_bytes()),'changed_entries':['classes.dex'],'installed':False,'note':'Postboot test only, original signature block retained as ROM metadata, not a new valid cryptographic signature'}
(r/'pbap-refresh-manifest.json').write_text(json.dumps(m,indent=2))
print(json.dumps(m,indent=2))
