from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED, ZipInfo

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'out' / 'iphone-landscape-compat-v0.1-2026-12-05'
OUT.mkdir(parents=True, exist_ok=True)
ZIP = OUT / 'fixo-iphone-landscape-compat-v0.1-test.zip'
SERVICE = '''#!/system/bin/sh
for n in $(seq 1 60); do
    [ "$(getprop sys.boot_completed)" = 1 ] && break
    sleep 1
done
/system/bin/am compat enable OVERRIDE_ANY_ORIENTATION_TO_USER com.oplus.linker >/dev/null 2>&1
'''
with ZipFile(ZIP, 'w', ZIP_DEFLATED) as module:
    module.writestr('module.prop', 'id=fixo_iphone_landscape_compat_trial\nname=iPhone Link Landscape Compatibility Trial\nversion=0.1\nversionCode=1\nauthor=MossBack360\ndescription=Use Android per-package orientation override for OPSynergy\n')
    module.writestr('customize.sh', 'set_perm "$MODPATH/service.sh" 0 0 0755\n')
    script = ZipInfo('service.sh')
    script.create_system = 3
    script.external_attr = 0o100755 << 16
    module.writestr(script, SERVICE)
with ZipFile(ZIP) as module:
    assert all('\\' not in n for n in module.namelist())
print(ZIP)
