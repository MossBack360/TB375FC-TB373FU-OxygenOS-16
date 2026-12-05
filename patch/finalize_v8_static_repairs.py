"""Finalize v8 using signed Settings and tested framework/resource fixes.

Run in WSL after stage_v8_native_repairs.py. Replacements are atomic because
the v8 tree was hardlinked from v7; this script must not change v7 in place.
"""

from pathlib import Path
import hashlib
import os
import shutil

tree = Path('/tmp/fixo-v8-repair-20261205')
assert tree.is_dir()
rom = Path('/tmp/fixo-rom-source')


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def replace(target: Path, source: Path, expected: str) -> None:
    assert sha(target) == expected, (target, sha(target))
    tmp = target.with_name(target.name + '.v8-tmp')
    shutil.copy2(source, tmp)
    os.replace(tmp, target)
    print(target, sha(target))


settings = tree / 'system_ext_a/system_ext_a/priv-app/Settings/Settings.apk'
replace(settings, Path('/tmp/fixo-v7-repair-20261204/system_ext_a/system_ext_a/priv-app/Settings/Settings.apk'),
        'fd47b79818ad845dad5d084b3e097d31af46ea04dd43f9bf71d98d11b8710ba1')

framework = tree / 'system_a/system_a/system/framework/oplus-framework.jar'
replace(framework, Path('/mnt/c/Users/GY/Documents/GitHub/temp/oplus-framework-multiapp-fixed.jar'),
        'd1e6ce599c0d154b784c968894eec7dea72b16d8349d9eb59d2e14b8987924da')

manifest = tree / 'system_a/system_a/my_manifest/build.prop'
old = manifest.read_text(encoding='utf-8')
before = 'Lenovo Xiaoxin Pad Pro 12.7 (2025)'
after = 'Lenovo Xiaoxin Pad Pro 12.7'
assert old.count(before) == 2
tmp = manifest.with_name(manifest.name + '.v8-tmp')
tmp.write_text(old.replace(before, after), encoding='utf-8', newline='\n')
shutil.copymode(manifest, tmp)
os.replace(tmp, manifest)
print(manifest, sha(manifest))

overlay = tree / 'product_a/product_a/overlay/FixOAboutCardOverlay.apk'
assert not overlay.exists()
shutil.copy2('/mnt/c/Users/GY/Documents/GitHub/temp/fixo-about-card-overlay/about-card-overlay.apk', overlay)
print(overlay, sha(overlay))

assert sha(settings) == 'f200f0552c67b25c1d1581eb10c2f0fe0173f4df51a8bd93095d690611a732cf'
assert sha(framework) == '288c820c62ba534fc80bcd994bc001554e2d8c2cfa40fa70435d9494c4fcbf5c'
