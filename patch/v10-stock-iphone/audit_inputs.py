from pathlib import Path
import hashlib
import json

tree = Path('/home/gy/fixo-rom/v9-stage-20261206')
snap = Path('/mnt/c/Users/GY/Documents/GitHub/temp/v9-solidification-20261206')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
for part in tree.iterdir():
    if not part.is_dir(): continue
    fs=part/part.name
    for build in fs.glob('**/build.prop'):
        if len(build.relative_to(fs).parts)>3:continue
        for line in build.read_text(errors='replace').splitlines():
            if any(k in line.lower() for k in ['hfp.', 'pbap.', 'fixo.hfp', 'fixo.iphone']):
                print('PROP',str(build.relative_to(tree)),line)
    for folder in [fs/'etc/extension',fs/'my_product/etc/extension',fs/'my_region/etc/extension',fs/'my_stock/etc/extension']:
        if folder.exists():
            for p in folder.glob('*.xml'):
                for line in p.read_text(errors='replace').splitlines():
                    if 'hfp_comm_shared_support' in line:print('FEATURE',str(p.relative_to(tree)),line.strip())
    for folder in [fs/'framework',fs/'system/framework']:
        if folder.exists():
            for p in folder.glob('*'):
                if 'bluetooth_common_ext' in p.name or 'telephony-common' in p.name:
                    print('JAR',str(p.relative_to(tree)),sha(p))
    for base in [fs/'app',fs/'priv-app',fs/'system/app',fs/'system/priv-app']:
        if base.exists():
            for p in base.iterdir():
                if any(k in p.name.lower() for k in ['dialer','incall','teleservice','mms','contacts','messag','bluetooth']):
                    for a in p.glob('*.apk'):print('APK',str(a.relative_to(tree)),sha(a))
print('PRE_SMS_SNAPSHOT',sha(snap/'telephony.jar'))
print('ORIGINAL_BT_SNAPSHOT',sha(snap/'bt_ext.jar'))
