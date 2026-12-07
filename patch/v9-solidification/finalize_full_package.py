"""Finalize and archive the v9 full package after successful image validation."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import zipfile


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for data in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(data)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--rom-root', required=True, type=Path)
    parser.add_argument('--date', default='2026-12-07')
    parser.add_argument('--resume', action='store_true', help='Resume before directory publication only')
    args = parser.parse_args()
    output = (args.rom_root / 'v9-build').resolve()
    building = output / 'full-package-2026-12-06.building'
    final = output / ('full-package-' + args.date)
    archive = output / ('OxygenOS_TB375FC_v9_full_' + args.date + '.zip')
    partial = archive.with_suffix('.zip.partial')
    assert building.is_dir() and not final.exists() and not archive.exists() and not partial.exists()
    assert building.resolve().parent == final.resolve().parent == output
    reference = args.rom_root / 'v9-build/full-package-2026-12-07-stock-initboot'
    super_image = output / 'package/image/super.img'
    assert super_image.stat().st_size == 9663676416
    expected_super = (output / 'rebuilt/super-v9.sha256').read_text().split()[0]
    image_target = building / 'image/super.img'
    if image_target.exists():
        assert args.resume and image_target.samefile(super_image)
    else:
        os.link(super_image, image_target)
    (building / 'image/super.img.sha256').write_text(expected_super + '  super.img\n')
    report = building / 'build-report'
    report.mkdir(exist_ok=args.resume)
    for name in ['result.json', 'secilc.log', 'super-layout.json', 'super-layout.txt',
                 'super-roundtrip.json']:
        shutil.copy2(output / 'preflight' / name, report / name)
    shutil.copy2(output / 'rebuilt/partition-sha256.txt', report / 'partition-sha256.txt')
    for name in ['system_a', 'system_ext_a', 'product_a']:
        shutil.copy2(output / 'rebuilt' / (name + '.fsck.log'), report / (name + '.fsck.log'))

    metadata = {}
    for path in sorted(building.rglob('*')):
        if not path.is_file() or path.name in {'.PACKAGE_INCOMPLETE', 'package-manifest.json', 'SHA256SUMS.txt'}:
            continue
        name = path.relative_to(building).as_posix()
        assert '\\' not in name
        if path.stat().st_size >= 512 * 1024 * 1024:
            print('HASHING ' + name, flush=True)
        metadata[name] = {'size': path.stat().st_size, 'sha256': sha(path)}
    assert metadata['image/super.img']['sha256'] == expected_super
    unchanged = {}
    for name in metadata:
        if name.startswith('image/') and name.endswith('.img') and name != 'image/super.img':
            other = reference / name
            target = building / name
            assert other.is_file() and target.samefile(other), name
            unchanged[target.name] = metadata[name]['sha256']
    scatter = {name: sha(reference / 'image' / name) for name in [
        'MT6897_Android_scatter.xml', 'MT6897_Android_scatter.txt',
    ]}
    manifest = {
        'version': 'OxygenOS 16 TB375FC v9', 'build_date': args.date,
        'release_type': 'local-test-candidate', 'device_boot_verified': False,
        'super_physical_bytes': 9663676416,
        'scatter_reference_sha256': scatter,
        'unchanged_reference_images': unchanged,
        'optional_not_native': ['HFP v0.2 bridge and Bluetooth compatibility APK',
                                'charge protection v0.8', 'fast-charge display hook'],
        'files': metadata,
    }
    manifest_path = building / 'package-manifest.json'
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    sums = [entry['sha256'] + '  ' + name for name, entry in metadata.items()]
    sums.append(sha(manifest_path) + '  package-manifest.json')
    (building / 'SHA256SUMS.txt').write_text('\n'.join(sums) + '\n', encoding='utf-8')
    spec = importlib.util.spec_from_file_location('package_verify', building / 'verify_package.py')
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    checker.verify(building, quick=True)  # Super was streamed and compared just above.
    (building / '.PACKAGE_INCOMPLETE').unlink()
    building.rename(final)
    print('FULL_DIRECTORY_READY ' + str(final), flush=True)

    prefix = 'OxygenOS_TB375FC_v9_full_' + args.date
    with zipfile.ZipFile(partial, 'w', allowZip64=True, compression=zipfile.ZIP_DEFLATED,
                         compresslevel=1) as target:
        for path in sorted(final.rglob('*')):
            if not path.is_file():
                continue
            name = prefix + '/' + path.relative_to(final).as_posix()
            assert '\\' not in name
            if path.stat().st_size >= 512 * 1024 * 1024:
                print('ARCHIVING ' + name, flush=True)
            method = zipfile.ZIP_STORED if path.suffix.lower() in {'.zip', '.apk'} else zipfile.ZIP_DEFLATED
            target.write(path, name, compress_type=method, compresslevel=1)
    print('VERIFYING_ZIP_CRC', flush=True)
    with zipfile.ZipFile(partial) as packed:
        assert all('\\' not in name and '..' not in name.split('/') for name in packed.namelist())
        assert packed.testzip() is None
    partial.rename(archive)
    digest = sha(archive)
    archive.with_suffix('.zip.sha256').write_text(digest + '  ' + archive.name + '\n')
    result = {'directory': str(final), 'zip': str(archive), 'zip_sha256': digest,
              'zip_bytes': archive.stat().st_size, 'super_sha256': expected_super,
              'super_bytes': 9663676416, 'device_boot_verified': False,
              'flash_mode': 'Download Only', 'preloader_selected': False}
    (output / 'BUILD_RESULT.json').write_text(json.dumps(result, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    print(json.dumps(result, indent=2, ensure_ascii=False), flush=True)


if __name__ == '__main__':
    main()
