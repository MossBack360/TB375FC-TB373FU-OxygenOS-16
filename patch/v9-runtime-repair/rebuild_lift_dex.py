"""Reassemble one DEX: inserting a new string requires sorted DEX tables."""
from pathlib import Path
import subprocess,hashlib
from zipfile import ZipFile
r=Path(__file__).resolve().parent
tool=Path(r'E:/工程/github/xiaoxin Oxygen/fixO/tools/apktool_3.0.3.jar')
original=r/'settings-classes5-original.dex'
with ZipFile(r/'Settings-v9.apk') as z: original.write_bytes(z.read('classes5.dex'))
cp=str(r)+';'+str(tool)
decoded=r/'settings-smali5'
if not decoded.exists():
    subprocess.run(['java','-Xmx4g','-cp',cp,'DexEdit','decode',str(original),str(decoded),str(r/'Settings-v9.apk')],check=True)
p=decoded/'com/android/settings/display/LiftToWakePreferenceController.smali'
s=p.read_text(encoding='utf-8')
assert s.count('wake_gesture_enabled')==2 and s.count('Landroid/provider/Settings$Secure;')==2
p.write_text(s.replace('wake_gesture_enabled','ambient_tilt_to_wake').replace('Landroid/provider/Settings$Secure;','Landroid/provider/Settings$Global;'),encoding='utf-8')
out=r/'classes5-lift-reassembled.dex'
assert not out.exists()
subprocess.run(['java','-Xmx4g','-cp',cp,'DexEdit','encode',str(decoded),str(out),str(original)],check=True)
print(hashlib.sha256(out.read_bytes()).hexdigest())
