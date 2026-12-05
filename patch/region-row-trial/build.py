from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'out' / 'region-row-trial-2026-12-05'
OUT.mkdir(parents=True, exist_ok=True)
ZIP = OUT / 'fixo-region-row-v0.1-test.zip'
with ZipFile(ZIP, 'w', ZIP_DEFLATED) as module:
    module.writestr('module.prop', 'id=fixo_region_row_trial\nname=OxygenOS International Region Trial\nversion=0.1\nversionCode=1\nauthor=MossBack360\ndescription=Test original OxygenOS ROW region flags without changing chosen locale\n')
    module.writestr('system.prop', 'ro.oplus.image.my_region.type=ROW_all\nro.oplus.pipeline.region=ROW\nro.vendor.oplus.regionmark=ROW\nro.oplus.image.my_region.version_name=1EP0000\n')
with ZipFile(ZIP) as module:
    assert all('\\' not in n for n in module.namelist())
print(ZIP)
