from pathlib import Path
import subprocess
root=Path(r'E:\工程\github\xiaoxin Oxygen\fixO')
w=Path(r'C:\Users\GY\Documents\GitHub\temp\v9-solidification-20261206')
s=(root/'patch/iphone-sms-contact-hook/app/src/main/java/dev/mossback360/fixo/iphonesms/ModuleMain.java').read_text()
imports=s[s.index('import android.content.Context;'):s.index('public final class ModuleMain')]
imports='\n'.join(l for l in imports.splitlines() if not any(t in l for t in ['libxposed','BaseDexClassLoader','AtomicBoolean']))
methods=s[s.index('    private static Context getPhoneContext'):s.rfind('}')]
source='package com.fixo.rom;\n'+imports+'''\npublic final class SmsSender {
 private static final String IPHONE_CONTACT_ACCOUNT="com.android.bluetooth.pbapsink";
 public static String resolve(Object owner,String title) {
  if(title==null || title.isEmpty() || isNumericAddress(title))return title;
  try {String result=findPreferredNumber(getPhoneContext(owner,owner.getClass()),title);return result==null?title:result;}
  catch(Throwable error){Log.w("FixOSmsSender","Lookup unavailable; original title preserved",error);return title;}
 }
'''+methods+'}\n'
folder=w/'native-java/com/fixo/rom';folder.mkdir(parents=True,exist_ok=True)
(folder/'SmsSender.java').write_text(source)
java=Path(r'C:\Program Files\Android\Android Studio\jbr\bin')
classes=w/'helper-classes';classes.mkdir(exist_ok=True)
subprocess.run([str(java/'javac.exe'),'-source','8','-target','8','-cp',r'C:\Android\platforms\android-30\android.jar','-d',str(classes),str(folder/'SmsSender.java')],check=True)
subprocess.run([str(java/'jar.exe'),'cf',str(w/'helpers.jar'),'-C',str(classes),'.'],check=True)
import os
os.environ['JAVA_HOME']=str(java.parent)
dex=w/'helper-dex';dex.mkdir(exist_ok=True)
subprocess.run([r'C:\Android\build-tools\36.0.0\d8.bat','--min-api','26','--output',str(dex),str(w/'helpers.jar')],check=True)
subprocess.run([str(java/'java.exe'),'-cp',str(w)+';'+str(root/'tools/apktool_3.0.3.jar'),'DexEdit','decode',str(dex/'classes.dex'),str(w/'helper-smali'),str(w/'helpers.jar')],check=True)
