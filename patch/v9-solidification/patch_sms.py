from pathlib import Path
import shutil,subprocess
w=Path(r'C:\Users\GY\Documents\GitHub\temp\v9-solidification-20261206')
f=w/'telephony-smali/com/oplus/internal/telephony/OplusSmsDispatchersControllerImpl.smali'
s=f.read_text();needle='.method public injectSmsFromPtc(Ljava/lang/String;Ljava/lang/String;)V\n    .locals 4\n';assert s.count(needle)==1
s=s.replace(needle,needle+'\n    invoke-static {p0, p2}, Lcom/fixo/rom/SmsSender;->resolve(Ljava/lang/Object;Ljava/lang/String;)Ljava/lang/String;\n    move-result-object p2\n')
f.write_text(s)
shutil.copytree(w/'helper-smali',w/'telephony-smali',dirs_exist_ok=True)
subprocess.run([r'C:\Program Files\Android\Android Studio\jbr\bin\java.exe','-cp',str(w)+r';E:\工程\github\xiaoxin Oxygen\fixO\tools\apktool_3.0.3.jar','DexEdit','encode',str(w/'telephony-smali'),str(w/'telephony-patched.dex'),str(w/'telephony-classes.dex')],check=True)
