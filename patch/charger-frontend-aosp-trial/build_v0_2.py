from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(r'C:\Users\GY\Documents\GitHub\globalColorOs\work\OxygenOS_GLO\filesystems\system\system\system\etc\res\images\charger\battery_scale.png')
OUT = ROOT / 'out' / 'charger-frontend-no-percent-v0.2-2026-12-06'
OUT.mkdir(parents=True, exist_ok=True)
ZIP = OUT / 'fixo-charger-frontend-no-percent-v0.2-test.zip'

# Omit percent_display to leave the optional percentage font unset. No executable, timing or power-key changes.
ANIMATION = '''animation: 3 1 charger/battery_scale

fail: charger/battery_fail
frame: 750 0 19
frame: 750 0 39
frame: 750 0 59
frame: 750 0 79
frame: 750 80 95
frame: 750 0 100
'''
with ZipFile(ZIP, 'w', ZIP_DEFLATED) as module:
    module.writestr('module.prop', 'id=fixo_charger_frontend_trial\nname=OxygenOS Charger Frontend Trial\nversion=0.2-no-percent-test\nversionCode=2\nauthor=MossBack360\ndescription=Six-frame charger animation without percentage text\n')
    module.write(SOURCE, 'system/product/etc/res/images/charger/battery_scale.png')
    module.writestr('system/product/etc/res/values/charger/animation.txt', ANIMATION)
with ZipFile(ZIP) as module:
    assert len([n for n in module.namelist() if n.startswith('system/')]) == 2
    assert all('\\' not in n for n in module.namelist())
print(ZIP)
