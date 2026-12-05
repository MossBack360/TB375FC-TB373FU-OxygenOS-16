from pathlib import Path
from zipfile import ZipFile
import subprocess

root = Path(r'C:\Users\GY\Documents\GitHub\temp\fixo-about-card-overlay')
res = root / 'res'
source = Path(r'E:\工程\github\xiaoxin Oxygen\fixO\out\settings-blue-red-card-confirmed-2026-09-08\Settings-global-polish-blue-red-card.apk')
res.mkdir(parents=True, exist_ok=True)
with ZipFile(source) as archive:
    for name in archive.namelist():
        if name.startswith('res/') and 'about_device_top_video_last_frame' in name:
            target = root / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(archive.read(name))
(root / 'AndroidManifest.xml').write_text('''<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="com.fixo.aboutcard.overlay"><application android:hasCode="false"/><overlay android:targetPackage="com.android.settings" android:isStatic="true" android:priority="999"/></manifest>''', encoding='utf-8')
aapt2 = r'C:\Android\build-tools\36.0.0\aapt2.exe'
flats = root / 'flats'
flats.mkdir(exist_ok=True)
subprocess.run([aapt2, 'compile', '--dir', str(res), '-o', str(flats)], check=True)
args = [aapt2, 'link', '-o', str(root / 'unsigned.apk'), '--manifest', str(root / 'AndroidManifest.xml'), '-I', r'C:\Android\platforms\android-30\android.jar', '--auto-add-overlay']
args.extend(str(p) for p in flats.iterdir())
subprocess.run(args, check=True)
print(root / 'unsigned.apk')
