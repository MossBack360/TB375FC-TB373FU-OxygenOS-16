from pathlib import Path
import re,subprocess
w=Path(r'C:\Users\GY\Documents\GitHub\temp\v9-solidification-20261206')
f=w/'bt_ext-smali/com/oplus/bluetooth/feature/ophone/OplusBluetoothOphoneManager.smali';s=f.read_text()
for name in ['isOphoneHfpCallShareSupport','isRemoteCallAcceptByLocal']:
 pattern=r'\.method public '+name+r'\(\)Z\n.*?\.end method'
 s,n=re.subn(pattern,'.method public '+name+'()Z\n    .locals 1\n    const/4 v0, 0x1\n    return v0\n.end method',s,flags=re.S);assert n==1
f.write_text(s)
subprocess.run([r'C:\Program Files\Android\Android Studio\jbr\bin\java.exe','-cp',str(w)+r';E:\工程\github\xiaoxin Oxygen\fixO\tools\apktool_3.0.3.jar','DexEdit','encode',w/'bt_ext-smali',w/'bt_ext-patched.dex',w/'bt_ext-classes.dex'],check=True)
