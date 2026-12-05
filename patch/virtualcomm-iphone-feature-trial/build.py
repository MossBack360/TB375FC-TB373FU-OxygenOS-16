from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
SOURCE = Path(r'C:\Users\GY\Documents\GitHub\temp\out\virtualcomm-backend-v1.3-ril-bypass-20261120\fixo-virtualcomm-backend-v1.3-ril-bypass.zip')
OUT = ROOT / 'out' / 'virtualcomm-iphone-feature-v1.4-2026-12-05'
OUT.mkdir(parents=True, exist_ok=True)
DEST = OUT / 'fixo-virtualcomm-backend-v1.4-iphone-feature-test.zip'
with ZipFile(SOURCE) as original, ZipFile(DEST, 'w', ZIP_DEFLATED) as updated:
    for item in original.infolist():
        data = original.read(item.filename)
        if item.filename == 'post-fs-data.sh':
            old = b'    oplus.software.radio.virtualmodem_cellinfo\n'
            new = old[:-1] + b' \\\n    oplus.software.radio.hfp_comm_shared_support\n'
            assert data.count(old) == 1
            data = data.replace(old, new)
        elif item.filename == 'module.prop':
            data = data.replace(b'version=1.3-virtual-ril-framework-bypass', b'version=1.4-iphone-feature-trial')
            data = data.replace(b'versionCode=13', b'versionCode=14')
        elif item.filename == 'customize.sh':
            guard = b'[ "$ACTUAL" = "$EXPECTED" ] || abort "Unexpected oplus-telephony-common.jar: $ACTUAL"'
            prior = b'853d5741aff3b73579728e730dd205fe5923c9c58e3598adc3cb12da5c1f8f70'
            assert data.count(guard) == 1
            data = data.replace(guard, b'[ "$ACTUAL" = "$EXPECTED" ] || [ "$ACTUAL" = "' + prior + b'" ] || abort "Unexpected oplus-telephony-common.jar: $ACTUAL"')
        updated.writestr(item, data)
with ZipFile(DEST) as check:
    assert all('\\' not in n for n in check.namelist())
    assert b'oplus.software.radio.hfp_comm_shared_support' in check.read('post-fs-data.sh')
print(DEST)
