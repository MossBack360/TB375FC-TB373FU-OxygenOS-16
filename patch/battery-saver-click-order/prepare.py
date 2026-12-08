from pathlib import Path
from zipfile import ZipFile
import hashlib,subprocess
r=Path(__file__).resolve().parent
p=r/'Battery-original.apk'
assert hashlib.sha256(p.read_bytes()).hexdigest()=='a4060e58a1564cb80e204c1e8a1715ef8a4ac3687b26bee1eb3795a642214e9d'
with ZipFile(p) as z: (r/'classes2-original.dex').write_bytes(z.read('classes2.dex'))
cp=str(r)+';E:/工程/github/xiaoxin Oxygen/fixO/tools/apktool_3.0.3.jar'
subprocess.run(['javac','-cp',cp,'-d',str(r),str(r/'SingleDexPatch.java')],check=True)
subprocess.run(['java','-cp',cp,'SingleDexPatch','export',str(r/'classes2-original.dex'),'Lcom/oplus/powermanager/fuelgaue/basic/customized/BatteryModePreference;',str(r/'BatteryModePreference-original.smali')],check=True)
print('Exact v10-matching input verified; one class exported')
