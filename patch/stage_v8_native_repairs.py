"""Stage v8's tested Settings, telephony bridge, and early SELinux fixes.

Run with WSL Python after making a hardlink clone of the v7 filesystem tree.
Each replacement uses os.replace so the v7 tree remains byte-for-byte intact.
"""

from pathlib import Path
import hashlib
import os
import shutil
import sys

TREE = Path(sys.argv[1] if len(sys.argv) > 1 else '/tmp/fixo-v8-repair-20261205')
assert TREE.name == 'fixo-v8-repair-20261205' and TREE.is_dir()
BASE = TREE / 'system_ext_a/system_ext_a'
SETTINGS = BASE / 'priv-app/Settings/Settings.apk'
TELEPHONY = BASE / 'framework/oplus-telephony-common.jar'
POLICY = BASE / 'etc/selinux/system_ext_sepolicy.cil'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def replace(path, source, expected):
    assert digest(path) == expected, (path, digest(path))
    tmp = path.with_name(path.name + '.fixo-v8-new')
    shutil.copy2(source, tmp)
    os.replace(tmp, path)
    print(path, digest(path))

replace(SETTINGS, Path('/mnt/c/Users/GY/Documents/GitHub/temp/Settings-v7-multiapp-fixed.apk'),
        'f200f0552c67b25c1d1581eb10c2f0fe0173f4df51a8bd93095d690611a732cf')
replace(TELEPHONY, Path('/tmp/fixo-rom-source/v7-build/staged-overrides/system_ext_a/framework/oplus-telephony-common.jar'),
        'e9faaab9b1552a8eb68919f4cb712ceafc7e5712a776f06f96cc25aae01f6275')

original = POLICY.read_bytes()
assert b'(allow shell sysfs_zram (file (getattr open read write)))' in original
assert b'FixO v8 native service policy' not in original
added = (b'\n; FixO v8 native service policy\n'
         b'(allow init vendor_configs_file (file (mounton)))\n'
         b'(allow charger shell_exec (file (entrypoint)))\n')
tmp = POLICY.with_name(POLICY.name + '.fixo-v8-new')
tmp.write_bytes(original + added)
shutil.copymode(POLICY, tmp)
os.replace(tmp, POLICY)
print(POLICY, digest(POLICY))
