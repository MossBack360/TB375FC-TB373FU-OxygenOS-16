"""Exact v9 Settings: bounded lift DEX patch and orientation-title string repair."""
from pathlib import Path
import hashlib, struct, json, sys
from zipfile import ZipFile, ZIP_DEFLATED
root=Path(__file__).resolve().parent
sys.path.insert(0,r'E:/工程/github/xiaoxin Oxygen/fixO/patch')
from build_global_polish import aligned_copy
def sha(b): return hashlib.sha256(b).hexdigest()
base=root/'Settings-v9.apk'
expected='f200f0552c67b25c1d1581eb10c2f0fe0173f4df51a8bd93095d690611a732cf'
assert sha(base.read_bytes())==expected
with ZipFile(base) as z:
    arsc=bytearray(z.read('resources.arsc'))
    dex=(root/'classes5-lift-reassembled.dex').read_bytes()
    assert sha(dex)=='2f9a7507fa8a531ac8c8c53bd4f68a75cd319f48819ae3f2188e9559e052d824'
    pool=struct.unpack_from('<H',arsc,2)[0]
    kind,header,size=struct.unpack_from('<HHI',arsc,pool)
    count,stylecount,flags,start,styles=struct.unpack_from('<5I',arsc,pool+8)
    assert kind==1 and flags&0x100 and not flags&1
    old=b'Portrait Orientation Lock'; new=b'Auto-rotate screen'
    changes=[]
    def length(p):
        a=arsc[p]
        return (((a&127)<<8)|arsc[p+1],p+2) if a&128 else (a,p+1)
    for i in range(count):
        p=pool+start+struct.unpack_from('<I',arsc,pool+header+i*4)[0]
        n,q=length(p); nb,q=length(q)
        if arsc[q:q+nb]!=old: continue
        assert n==len(old) and arsc[q+nb]==0
        assert i>=stylecount or struct.unpack_from('<I',arsc,pool+header+count*4+i*4)[0]==0xffffffff
        encoded=bytes([len(new),len(new)])+new+b'\0'
        span=q+nb+1-p
        assert len(encoded)<=span
        arsc[p:p+span]=encoded+bytes(span-len(encoded))
        changes.append({'string_index':i,'offset':p,'length':span})
    assert len(changes)==1,changes
    out=root/'Settings-v9-lift-title-v0.2-test.apk'
    assert not out.exists()
    aligned_copy(z,out,{'classes5.dex':dex,'resources.arsc':bytes(arsc)})
raw=base.read_bytes()
end=raw.rfind(b'PK\x05\x06'); cd=struct.unpack_from('<I',raw,end+16)[0]
assert raw[cd-16:cd]==b'APK Sig Block 42'
size=struct.unpack_from('<Q',raw,cd-24)[0]; block=raw[cd-size-8:cd]
data=out.read_bytes(); end=data.rfind(b'PK\x05\x06'); cd=struct.unpack_from('<I',data,end+16)[0]
data=bytearray(data[:cd]+block+data[cd:])
struct.pack_into('<I',data,end+len(block)+16,cd+len(block))
out.write_bytes(data)
with ZipFile(base) as a,ZipFile(out) as b:
    assert a.namelist()==b.namelist() and b.testzip() is None
    assert [n for n in a.namelist() if a.read(n)!=b.read(n)]==['classes5.dex','resources.arsc']
result=sha(out.read_bytes())
service=f'''#!/system/bin/sh
MODDIR=${{0%/*}}
if [ "$1" != --apply ]; then
    until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
    sleep 10
    exec su -mm -c "sh '$MODDIR/service.sh' --apply" >"$MODDIR/runtime.log" 2>&1
fi
target=/system_ext/priv-app/Settings/Settings.apk
actual=$(sha256sum "$target"); actual=${{actual%% *}}
[ "$actual" = {result} ] && exit 0
[ "$actual" = {expected} ] || {{ echo 'Base mismatch'; exit 1; }}
chmod 0644 "$MODDIR/payload/Settings.apk" || exit 1
chcon u:object_r:system_file:s0 "$MODDIR/payload/Settings.apk" || exit 1
mount --bind "$MODDIR/payload/Settings.apk" "$target" || exit 1
actual=$(sha256sum "$target"); actual=${{actual%% *}}
[ "$actual" = {result} ] || {{ umount "$target"; exit 1; }}
am force-stop com.android.settings
echo settings-lift-title-overlay=ok
sha256sum "$target"
'''.encode()
entries={'module.prop':b'id=fixo_settings_confirmed\nname=FixO v9 Settings lift and orientation title test\nversion=9.2-test\nversionCode=902\nauthor=MossBack360\ndescription=Postboot single-DEX lift controller and auto-rotation title repair.\n','service.sh':service,'payload/Settings.apk':out.read_bytes()}
dest=root/'fixo-settings-v9-lift-title-v0.2-test.zip'
assert not dest.exists()
with ZipFile(dest,'w',ZIP_DEFLATED) as z:
    for name,data in entries.items():
        assert '\\' not in name
        z.writestr(name,data)
with ZipFile(dest) as z:
    assert z.testzip() is None and set(z.namelist())==set(entries)
manifest={'source_apk':expected,'result_apk':result,'changed_entries':['classes5.dex','resources.arsc'],'arsc_ranges':changes,'zip_sha256':sha(dest.read_bytes()),'method':'postboot mount only; modified APK is not newly cryptographically signed','installed':False}
(root/'settings-lift-title-v0.2-manifest.json').write_text(json.dumps(manifest,indent=2))
print(json.dumps(manifest,indent=2))
