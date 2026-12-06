from pathlib import Path
import subprocess,zipfile,hashlib,os
r=Path(__file__).parent
sdk=Path(r'C:\Android');bt=sdk/'build-tools/36.0.0'
jdk=Path(r'C:\Program Files\Android\Android Studio\jbr\bin')
env=os.environ.copy();env['JAVA_HOME']=str(jdk.parent)
api=Path(env.get('XPOSED_API_JAR',r'C:\Users\GY\Documents\GitHub\temp\xposed-api-102.jar'))
def run(args):subprocess.run([str(x) for x in args],check=True,env=env)
pkg='io.github.mossback360.quickcornertrace'
(r/'AndroidManifest.xml').write_text(f'''<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="{pkg}" android:versionCode="7" android:versionName="0.7-test"><uses-sdk android:minSdkVersion="30" android:targetSdkVersion="36"/><application android:label="Recents uniform screen corners" android:hasCode="true"/></manifest>''',encoding='utf8')
classes=r/'classes';classes.mkdir(exist_ok=True)
run([jdk/'javac.exe','-encoding','UTF-8','--release','17','-classpath',str(sdk/'platforms/android-30/android.jar')+os.pathsep+str(api),'-d',classes,r/'QuickCornerTrace.java'])
dex=r/'dex';dex.mkdir(exist_ok=True)
run([bt/'d8.bat','--min-api','30','--lib',sdk/'platforms/android-30/android.jar','--classpath',api,'--output',dex,*classes.rglob('*.class')])
unsigned=r/'unsigned.apk'
run([bt/'aapt2.exe','link','-o',unsigned,'--manifest',r/'AndroidManifest.xml','-I',sdk/'platforms/android-30/android.jar'])
with zipfile.ZipFile(unsigned,'a',zipfile.ZIP_DEFLATED) as z:
 z.write(dex/'classes.dex','classes.dex')
 z.writestr('META-INF/xposed/java_init.list',pkg+'.QuickCornerTrace\n')
 z.writestr('META-INF/xposed/scope.list','com.android.launcher\n')
 z.writestr('META-INF/xposed/module.prop','minApiVersion=102\ntargetApiVersion=102\nstaticScope=true\nexceptionMode=protective\n')
aligned=r/'aligned.apk';out=r/'launcher-recents-uniform-corner-v0.7-test.apk'
run([bt/'zipalign.exe','-f','4',unsigned,aligned])
run([bt/'apksigner.bat','sign','--ks',Path.home()/'.android/debug.keystore','--ks-pass','pass:android','--key-pass','pass:android','--out',out,aligned])
run([bt/'apksigner.bat','verify',out])
with zipfile.ZipFile(out) as z:assert all('\\' not in n for n in z.namelist())
print(out,hashlib.sha256(out.read_bytes()).hexdigest())
