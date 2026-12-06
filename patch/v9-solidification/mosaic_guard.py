from pathlib import Path
import subprocess
w=Path(r'C:\Users\GY\Documents\GitHub\temp\v9-solidification-20261206');f=w/'services-smali/com/android/server/wm/OplusFlexibleWindowAnimationUtils.smali';s=f.read_text()
n='    # Full-resolution clear preview; stock low-resolution v4 remains for Gaussian blur.\n'
a='''    const/4 v10, 0x0
    cmpg-float v11, p5, v10
    if-lez v11, :fixo_preview_fallback
    cmpg-float v11, p5, v5
    if-gez v11, :fixo_preview_fallback
    invoke-virtual {v0}, Landroid/graphics/Rect;->width()I
    move-result v10
    if-lez v10, :fixo_preview_fallback
    invoke-virtual {v0}, Landroid/graphics/Rect;->height()I
    move-result v10
    if-lez v10, :fixo_preview_fallback
'''
assert s.count(n)==1;s=s.replace(n,n+a);f.write_text(s)
subprocess.run([r'C:\Program Files\Android\Android Studio\jbr\bin\java.exe','-cp',str(w)+r';E:\工程\github\xiaoxin Oxygen\fixO\tools\apktool_3.0.3.jar','DexEdit','encode',str(w/'services-smali'),str(w/'services-patched.dex'),str(w/'services-classes2.dex')],check=True)
