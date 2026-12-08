from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import sys,struct,hashlib,zlib,json,subprocess
r=Path(__file__).resolve().parent
sys.path.insert(0,r'E:/工程/github/xiaoxin Oxygen/fixO/patch')
from build_global_polish import aligned_copy
def sha(b): return hashlib.sha256(b).hexdigest()
source=r/'Battery-original.apk'; raw=source.read_bytes()
baseline='a4060e58a1564cb80e204c1e8a1715ef8a4ac3687b26bee1eb3795a642214e9d'
assert sha(raw)==baseline
dex=(r/'classes2-patched-verified.dex').read_bytes()
assert hashlib.sha1(dex[32:]).digest()==dex[12:32]
assert (zlib.adler32(dex[12:])&0xffffffff)==struct.unpack_from('<I',dex,8)[0]
assert len(dex)==struct.unpack_from('<I',dex,32)[0]
apk=r/'Battery-power-save-click-v0.1-test.apk'; assert not apk.exists()
with ZipFile(source) as z: aligned_copy(z,apk,{'classes2.dex':dex})
end=raw.rfind(b'PK\x05\x06'); cd=struct.unpack_from('<I',raw,end+16)[0]
assert raw[cd-16:cd]==b'APK Sig Block 42'
size=struct.unpack_from('<Q',raw,cd-24)[0]; block=raw[cd-size-8:cd]
data=apk.read_bytes(); end=data.rfind(b'PK\x05\x06'); cd=struct.unpack_from('<I',data,end+16)[0]
data=bytearray(data[:cd]+block+data[cd:]); struct.pack_into('<I',data,end+len(block)+16,cd+len(block)); apk.write_bytes(data)
with ZipFile(source) as a,ZipFile(apk) as b:
    assert a.namelist()==b.namelist() and b.testzip() is None
    assert [n for n in a.namelist() if a.read(n)!=b.read(n)]==['classes2.dex']
subprocess.run([r'C:/Android/build-tools/36.0.0/zipalign.exe','-c','-P','16','4',str(apk)],check=True)
result=sha(apk.read_bytes())
script=f'''#!/system/bin/sh
MODDIR=${{0%/*}}
if [ "$1" != --apply ]; then
    until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
    sleep 10
    exec su -mm -c "sh '$MODDIR/service.sh' --apply" >"$MODDIR/runtime.log" 2>&1
fi
target=/system_ext/app/Battery/Battery.apk
actual=$(sha256sum "$target"); actual=${{actual%% *}}
[ "$actual" = {result} ] && exit 0
[ "$actual" = {baseline} ] || {{ echo 'Base hash mismatch; overlay skipped'; exit 1; }}
chmod 0644 "$MODDIR/payload/Battery.apk" || exit 1
chcon u:object_r:system_file:s0 "$MODDIR/payload/Battery.apk" || exit 1
mount --bind "$MODDIR/payload/Battery.apk" "$target" || exit 1
actual=$(sha256sum "$target"); actual=${{actual%% *}}
[ "$actual" = {result} ] || {{ umount -l "$target"; echo 'Hash verification failed; rolled back'; exit 1; }}
am force-stop com.oplus.battery
echo battery-saver-click-overlay=ok
sha256sum "$target"
'''.encode()
entries={'module.prop':b'id=fixo_battery_saver_click\nname=FixO Battery saver click test\nversion=0.1-test\nversionCode=1\nauthor=MossBack360\ndescription=Preserve OEM prompt and dark-mode preference; gate theme/selection on PowerManager success.\n','service.sh':script,'payload/Battery.apk':apk.read_bytes()}
zip_path=r/'fixo-battery-saver-click-v0.1-test.zip'; assert not zip_path.exists()
with ZipFile(zip_path,'w',ZIP_DEFLATED) as z:
    for n,b in entries.items():
        assert '\\' not in n
        z.writestr(n,b)
with ZipFile(zip_path) as z: assert set(z.namelist())==set(entries) and z.testzip() is None
manifest={'source_apk_sha256':baseline,'result_apk_sha256':result,'classes2_sha256':sha(dex),'zip_sha256':sha(zip_path.read_bytes()),'changed_entries':['classes2.dex'],'changed_class':'com.oplus.powermanager.fuelgaue.basic.customized.BatteryModePreference','class_count':2775,'unchanged_other_classes':2774,'unchanged_other_classes_normalization':'explicit zero/null static defaults and omitted defaults are equivalent; executable instructions not normalized','preserves':['first-use prompt and acknowledgement preference','auto-dark preference and user choices','original 50ms delayed theme callback for prompt path','balanced/high-performance paths and theme restoration','all resource and manifest entries'],'device_tested':False,'installed':False,'v10_tree_changed':False,'delivery':'offline postboot Magisk trial only; not an early-scan APK','signature_note':'Original signer metadata retained, not a newly valid cryptographic signature'}
(r/'BUILD_RESULT.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(manifest,ensure_ascii=False,indent=2))
