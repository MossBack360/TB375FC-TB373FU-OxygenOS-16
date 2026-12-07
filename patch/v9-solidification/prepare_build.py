"""Finalize build metadata and compile-check the staged v9 policy; no device I/O."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess

TREE = Path('/home/gy/fixo-rom/v9-stage-20261206')
OUT = Path('/tmp/fixo-rom-source/v9-build')
VENDOR = Path('/home/gy/fixo-rom/v9-vendor-policy-audit-20261206')


def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def atomic_text(path, text):
    temp = path.with_name(path.name + '.v9-build-new')
    temp.write_text(text, encoding='utf-8', newline='\n')
    temp.chmod(path.stat().st_mode & 0o777 if path.exists() else 0o644)
    os.replace(temp, path)


def main():
    assert TREE.is_dir() and (OUT / 'filesystems').is_dir()
    vendor = VENDOR / 'etc/selinux'
    version = (vendor / 'plat_sepolicy_vers.txt').read_text().strip()
    assert version == '34.0', version
    result = OUT / 'preflight'
    result.mkdir(exist_ok=True)

    # Explicit entries for every newly introduced init file.
    additions = {
        'system_a': [
            'system_a/system/etc/init/fixo-v9-state.rc',
            'system_a/system/etc/init/fixo-iphone-orientation.rc',
        ],
        'product_a': ['product_a/overlay/FixOFluidCapsuleHeight.apk'],
    }
    for part, paths in additions.items():
        config = OUT / 'filesystems' / part / 'config'
        fs = config / (part + '_fs_config')
        text = fs.read_text()
        present = {line.split()[0] for line in text.splitlines() if line.strip()}
        for name in paths:
            assert (TREE / part / name).is_file()
            if name not in present:
                text = text.rstrip() + '\n' + name + ' 0 0 0644\n'
        atomic_text(fs, text)
        for contexts in config.glob(part + '_file_contexts*'):
            text = contexts.read_text()
            for name in paths:
                pattern = '/' + name.replace('.', r'\.')
                if pattern not in text:
                    text = text.rstrip() + '\n' + pattern + ' u:object_r:system_file:s0\n'
            atomic_text(contexts, text)

    # Keep the split-policy digest consistent with the actual CIL + current mapping.
    policy_dir = TREE / 'system_ext_a/system_ext_a/etc/selinux'
    mapping = policy_dir / 'mapping/202504.cil'
    assert mapping.is_file()
    digest_file = policy_dir / 'system_ext_sepolicy_and_mapping.sha256'
    backup = OUT / 'pre-build-backups/system_ext_sepolicy_and_mapping.sha256'
    backup.parent.mkdir(parents=True, exist_ok=True)
    if not backup.exists():
        shutil.copy2(digest_file, backup)
    digest = hashlib.sha256(
        (policy_dir / 'system_ext_sepolicy.cil').read_bytes() + mapping.read_bytes()
    ).hexdigest()
    atomic_text(digest_file, digest + '\n')

    inputs = []
    for part, prefix in [('system_a', 'system_a/system'),
                         ('system_ext_a', 'system_ext_a'),
                         ('product_a', 'product_a')]:
        folder = TREE / part / prefix / 'etc/selinux'
        stem = {'system_a': 'plat', 'system_ext_a': 'system_ext', 'product_a': 'product'}[part]
        inputs.append(folder / (stem + '_sepolicy.cil'))
        for name in [version + '.cil', version + '.compat.cil']:
            path = folder / 'mapping' / name
            if path.exists():
                inputs.append(path)
    inputs += [vendor / 'plat_pub_versioned.cil', vendor / 'vendor_sepolicy.cil']
    odm = VENDOR / 'odm/etc/selinux/odm_sepolicy.cil'
    if odm.exists():
        inputs.append(odm)
    assert all(p.exists() for p in inputs)
    command = ['secilc', '-m', '-M', 'true', '-G', '-c', '33', '-N',
               '-o', str(result / 'merged-policy.bin'),
               '-f', str(result / 'merged-policy-file-contexts'), *map(str, inputs)]
    run = subprocess.run(command, text=True, capture_output=True)
    (result / 'secilc.log').write_text(run.stdout + run.stderr, encoding='utf-8')
    if run.returncode:
        raise RuntimeError('Merged policy rejected; see ' + str(result / 'secilc.log'))
    assert (result / 'merged-policy.bin').stat().st_size > 1_000_000

    scripts = sorted((TREE / 'system_a/system_a/system/etc/fixo').glob('*.sh'))
    for script in scripts:
        assert b'\r' not in script.read_bytes(), script
        subprocess.run(['/bin/sh', '-n', str(script)], check=True)
    report = {
        'tree': str(TREE), 'vendor_policy_version': version,
        'vendor_policy_source': str(vendor),
        'policy_inputs': {str(p): sha(p) for p in inputs},
        'merged_policy_sha256': sha(result / 'merged-policy.bin'),
        'system_ext_policy_digest': digest,
        'active_vendor_precompiled_policy': any(
            (folder / 'precompiled_sepolicy').exists()
            for folder in [vendor, VENDOR / 'odm/etc/selinux']),
        'shell_scripts_parsed': len(scripts),
        'neverallow_note': 'Same -N compatibility mode as v8 and runtime split-policy compilation; not a strict neverallow pass.',
        'device_boot_verified': False,
    }
    atomic_text(result / 'result.json', json.dumps(report, indent=2) + '\n')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
