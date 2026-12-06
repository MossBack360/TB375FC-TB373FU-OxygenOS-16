from pathlib import Path
import subprocess
w=Path(r'C:\Users\GY\Documents\GitHub\temp\v9-solidification-20261206')
f=w/'systemui-smali/com/oplus/systemui/volume/utils/VolumeBlurManager.smali';s=f.read_text()
needle='.method public final getVolumePanelBackground(Landroid/content/Context;ZLandroid/view/View;IF)Landroid/graphics/drawable/Drawable;\n    .locals 9\n'
assert s.count(needle)==1
s=s.replace(needle,needle+'\n    invoke-static {p5}, Lcom/oplus/systemui/volume/utils/VolumeBlurManager;->fixoPanelRadius(F)F\n    move-result p5\n')
s+='''
.method private static fixoPanelRadius(F)F
    .locals 3
    :try_start_fixo
    const-string v0, "ro.oplus.display.rc.size"
    const-string v1, ""
    invoke-static {v0, v1}, Landroid/os/SystemProperties;->get(Ljava/lang/String;Ljava/lang/String;)Ljava/lang/String;
    move-result-object v0
    const-string v1, ","
    invoke-virtual {v0, v1}, Ljava/lang/String;->split(Ljava/lang/String;)[Ljava/lang/String;
    move-result-object v0
    const/4 v1, 0x0
    aget-object v0, v0, v1
    invoke-virtual {v0}, Ljava/lang/String;->trim()Ljava/lang/String;
    move-result-object v0
    invoke-static {v0}, Ljava/lang/Float;->parseFloat(Ljava/lang/String;)F
    move-result v0
    invoke-static {v0}, Ljava/lang/Float;->isFinite(F)Z
    move-result v2
    if-eqz v2, :fixo_fallback
    const/4 v1, 0x0
    cmpg-float v1, v0, v1
    if-ltz v1, :fixo_fallback
    :try_end_fixo
    return v0
    .catch Ljava/lang/RuntimeException; {:try_start_fixo .. :try_end_fixo} :fixo_exception
    :fixo_exception
    move-exception v0
    :fixo_fallback
    return p0
.end method
'''
f.write_text(s)
subprocess.run([r'C:\Program Files\Android\Android Studio\jbr\bin\java.exe','-cp',str(w)+r';E:\工程\github\xiaoxin Oxygen\fixO\tools\apktool_3.0.3.jar','DexEdit','encode',str(w/'systemui-smali'),str(w/'systemui-patched.dex'),str(w/'systemui-classes6.dex')],check=True)
