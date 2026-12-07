"""Bounded raw DEX lift-controller repair for the exact live v9 Settings."""
raise SystemExit('ABANDONED: new string breaks sorted DEX IDs. Use rebuild_lift_dex.py; never install this raw candidate.')
from pathlib import Path
import sys, struct, hashlib, json
from zipfile import ZipFile
sys.path.insert(0, str(Path(r'E:/工程/github/xiaoxin Oxygen/fixO/patch')))
from build_zui_camera_sr_v2 import DexTables

root = Path(__file__).resolve().parent
apk = root / 'Settings-v9.apk'
assert hashlib.sha256(apk.read_bytes()).hexdigest() == 'f200f0552c67b25c1d1581eb10c2f0fe0173f4df51a8bd93095d690611a732cf'
with ZipFile(apk) as z:
    original = z.read('classes5.dex')
dex = DexTables(original)
def uleb(off):
    value=shift=0
    while True:
        b=dex.data[off]; off+=1; value|=(b&127)<<shift
        if b<128: return value,off
        shift+=7
count,off=struct.unpack_from('<II',original,96)
codes={}
for i in range(count):
    ci,*_=struct.unpack_from('<8I',original,off+32*i)
    if dex.types[ci]!='Lcom/android/settings/display/LiftToWakePreferenceController;': continue
    p=struct.unpack_from('<I',original,off+32*i+24)[0]
    sizes=[]
    for _ in range(4): n,p=uleb(p); sizes.append(n)
    for _ in range(sizes[0]+sizes[1]):
        _,p=uleb(p); _,p=uleb(p)
    for total in sizes[2:]:
        idx=0
        for _ in range(total):
            diff,p=uleb(p); idx+=diff; _,p=uleb(p); code,p=uleb(p)
            if code: codes[dex.methods[idx][1]]=(code+16,struct.unpack_from('<I',original,code+12)[0]*2)
assert {'onPreferenceChange','updateState'} <= codes.keys()
ranges=[]
for method,api in [('onPreferenceChange','putInt'),('updateState','getInt')]:
    start,size=codes[method]
    desc='(Landroid/content/ContentResolver;Ljava/lang/String;I)'+('Z' if api=='putInt' else 'I')
    old=dex.method('Landroid/provider/Settings$Secure;',api,desc)
    new=dex.method('Landroid/provider/Settings$Global;',api,desc)
    hits=[p for p in range(start,start+size-5,2) if dex.data[p]==0x71 and struct.unpack_from('<H',dex.data,p+2)[0]==old]
    assert len(hits)==1,(method,hits)
    p=hits[0]+2; struct.pack_into('<H',dex.data,p,new); ranges.append((p,2))
# Both keys have exactly 20 ASCII characters; no string-table relocation.
old=b'wake_gesture_enabled'; new=b'ambient_tilt_to_wake'
assert len(old)==len(new)==20 and dex.data.count(old+b'\0')==1
idx=dex.strings.index(old.decode())
opcode=0x1a if idx<=65535 else 0x1b
pattern=struct.pack('<H' if idx<=65535 else '<I',idx)
refs=[]
for start,size in codes.values():
    refs += [p for p in range(start,start+size-len(pattern)-1,2) if dex.data[p]==opcode and dex.data[p+2:p+2+len(pattern)]==pattern]
assert len(refs)==2
all_refs=[p for p in range(0,len(original)-len(pattern)-1,2) if original[p]==opcode and original[p+2:p+2+len(pattern)]==pattern]
assert sorted(all_refs)==sorted(refs), 'Shared string is used outside the audited controller'
p=dex.data.index(old+b'\0'); dex.data[p:p+20]=new; ranges.append((p,20))
patched=dex.finish(original,ranges)
dest=root/'classes5-lift-fixed.dex'
assert not dest.exists()
dest.write_bytes(patched)
(root/'lift-dex-manifest.json').write_text(json.dumps({'source_dex':hashlib.sha256(original).hexdigest(),'patched_dex':hashlib.sha256(patched).hexdigest(),'ranges':ranges,'changed_apk_entry':'classes5.dex','installed':False},indent=2))
print('Bounded DEX validated:',hashlib.sha256(patched).hexdigest())
