from pathlib import Path
import os,subprocess,shutil
w=Path(r'C:\Users\GY\Documents\GitHub\temp\v9-solidification-20261206');j=Path(r'C:\Program Files\Android\Android Studio\jbr\bin');cp=str(w)+r';E:\工程\github\xiaoxin Oxygen\fixO\tools\apktool_3.0.3.jar'
c=w/'corner-classes';c.mkdir(exist_ok=True)
subprocess.run([j/'javac.exe','--release','8','-cp',r'C:\Android\platforms\android-30\android.jar','-d',c,w/'native-java/com/fixo/rom/RecentsCorners.java'],check=True)
subprocess.run([j/'jar.exe','cf',w/'corners.jar','-C',c,'.'],check=True)
os.environ['JAVA_HOME']=str(j.parent);d=w/'corner-dex';d.mkdir(exist_ok=True)
subprocess.run([r'C:\Android\build-tools\36.0.0\d8.bat','--min-api','26','--output',d,w/'corners.jar'],check=True)
subprocess.run([j/'java.exe','-cp',cp,'DexEdit','decode',d/'classes.dex',w/'corner-smali',w/'corners.jar'],check=True)
shutil.copytree(w/'corner-smali',w/'launcher-smali4',dirs_exist_ok=True)
f=w/'launcher-smali4/com/android/quickstep/views/OplusTaskThumbnailViewImpl.smali';s=f.read_text()
n='.method private final calculateCornerRadius()F';assert s.count(n)==1;s=s.replace(n,'.method private final fixoOriginalCalculateCornerRadius()F')
s+='''
.method private final calculateCornerRadius()F
    .locals 1
    invoke-direct {p0}, Lcom/android/quickstep/views/OplusTaskThumbnailViewImpl;->fixoOriginalCalculateCornerRadius()F
    move-result v0
    invoke-static {p0, v0}, Lcom/fixo/rom/RecentsCorners;->thumbnail(Ljava/lang/Object;F)F
    move-result v0
    return v0
.end method
''';f.write_text(s)
f=w/'launcher-smali3/com/android/quickstep/util/TaskViewSimulator.smali';s=f.read_text();start=s.index('.method public onBuildTargetParams(Lcom/android/quickstep/util/SurfaceTransaction$SurfaceProperties;');end=s.index('.end method',start)
m=s[start:end];needle='    move-result v0\n\n    invoke-virtual {p3, v0, p2},'
assert m.count(needle)==1
m=m.replace(needle,'    move-result v0\n\n    invoke-static {p0, v0}, Lcom/fixo/rom/RecentsCorners;->live(Ljava/lang/Object;F)F\n    move-result v0\n\n    invoke-virtual {p3, v0, p2},');s=s[:start]+m+s[end:];f.write_text(s)
for n in [3,4]:subprocess.run([j/'java.exe','-cp',cp,'DexEdit','encode',w/f'launcher-smali{n}',w/f'launcher-patched{n}.dex',w/f'launcher-classes{n}.dex'],check=True)
