"""Create a separate v9 distribution with the owner's supplied stock init_boot."""
from pathlib import Path
import argparse
import hashlib
import importlib.util
import json
import os
import shutil
import struct
import zipfile


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--build-root', type=Path, required=True)
    parser.add_argument('--stock-initboot', type=Path, required=True)
    args = parser.parse_args()
    root = args.build_root.resolve()
    base = root / 'full-package-2026-12-07'
    building = root / 'full-package-2026-12-07-stock-initboot.building'
    final = root / 'full-package-2026-12-07-stock-initboot'
    archive = root / 'OxygenOS_TB375FC_v9_full_stock-initboot_2026-12-07.zip'
    partial = archive.with_suffix('.zip.partial')
    assert base.is_dir() and all(not p.exists() for p in [building, final, archive, partial])
    expected = '7138f0e13e396c57e6860b24c1f9ddb9fec77a7400347f6231ac36aab533602b'
    assert args.stock_initboot.stat().st_size == 8388608
    assert sha(args.stock_initboot) == expected
    with args.stock_initboot.open('rb') as stream:
        header = stream.read(44)
    assert header[:8] == b'ANDROID!'
    kernel, ramdisk = struct.unpack_from('<II', header, 8)
    version = struct.unpack_from('<I', header, 40)[0]
    assert kernel == 0 and 0 < ramdisk < 8388608 and version == 4
    manifest = json.loads((base / 'package-manifest.json').read_text(encoding='utf-8'))
    old_files = manifest['files']
    building.mkdir()
    for name, meta in old_files.items():
        assert '\\' not in name and '..' not in name.split('/') and not name.startswith('/')
        source, target = base / name, building / name
        assert source.is_file() and source.stat().st_size == meta['size'], name
        target.parent.mkdir(parents=True, exist_ok=True)
        if name == 'image/init_boot.img':
            shutil.copy2(args.stock_initboot, target)  # Never write through the old image's hardlinks.
        elif name.startswith('image/') and name.endswith('.img'):
            os.link(source, target)
        else:
            shutil.copy2(source, target)

    readme = building / '刷机说明.txt'
    body = readme.read_text(encoding='utf-8')
    body = body.replace('未替换内核、未升级 init_boot 中的 Magisk。',
                        '未替换内核；本上传版另将 init_boot 换成用户提供的原版。')
    note = ('v9 原版 init_boot 上传版 — 2026-12-07\n'
            'init_boot.img 使用用户提供的原版文件，未添加 Magisk 修补。\n'
            'super 和其他镜像与已交付 v9 一致，烧录选择和分区布局不变。\n'
            '可选 Magisk/LSPosed 模块不默认生效；需要时自行准备 Root/框架。\n'
            'v9 基线已获用户基本启动确认；本 init_boot 组合尚未实机启动验证。\n\n')
    readme.write_text(note + body, encoding='utf-8')
    override = {'source': str(args.stock_initboot), 'sha256': expected, 'bytes': 8388608,
                'boot_header_version': version, 'ramdisk_bytes': ramdisk,
                'replaced_sha256': old_files['image/init_boot.img']['sha256'],
                'super_unchanged': True, 'device_boot_verified': False}
    (building / 'build-report/stock-initboot.json').write_text(
        json.dumps(override, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    metadata = {}
    for path in sorted(building.rglob('*')):
        if not path.is_file():
            continue
        name = path.relative_to(building).as_posix()
        if path.stat().st_size > 512 * 1024 * 1024:
            print('HASHING ' + name, flush=True)
        metadata[name] = {'size': path.stat().st_size, 'sha256': sha(path)}
    changes = {name for name in set(metadata) | set(old_files) if metadata.get(name) != old_files.get(name)}
    assert changes == {'image/init_boot.img', '刷机说明.txt', 'build-report/stock-initboot.json'}, changes
    manifest['files'] = metadata
    manifest['package_variant'] = 'stock-initboot-upload'
    manifest['device_boot_verified'] = False
    manifest['base_basic_boot_owner_confirmed'] = True
    manifest['init_boot_override'] = override
    del manifest['unchanged_reference_images']['init_boot.img']
    manifest_path = building / 'package-manifest.json'
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    sums = [meta['sha256'] + '  ' + name for name, meta in metadata.items()]
    sums.append(sha(manifest_path) + '  package-manifest.json')
    (building / 'SHA256SUMS.txt').write_text('\n'.join(sums) + '\n', encoding='utf-8')
    spec = importlib.util.spec_from_file_location('package_verify', building / 'verify_package.py')
    checker = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(checker)
    checker.verify(building, quick=True)  # Super hash was already compared above.
    building.rename(final)
    print('FULL_DIRECTORY_READY ' + str(final), flush=True)
    prefix = archive.stem
    with zipfile.ZipFile(partial, 'w', compression=zipfile.ZIP_DEFLATED,
                         compresslevel=1, allowZip64=True) as target:
        for path in sorted(final.rglob('*')):
            if not path.is_file():
                continue
            name = prefix + '/' + path.relative_to(final).as_posix()
            assert '\\' not in name
            if path.stat().st_size > 512 * 1024 * 1024:
                print('ARCHIVING ' + name, flush=True)
            method = zipfile.ZIP_STORED if path.suffix.lower() in {'.apk', '.zip'} else zipfile.ZIP_DEFLATED
            target.write(path, name, compress_type=method, compresslevel=1)
    print('VERIFYING_ZIP_CRC', flush=True)
    with zipfile.ZipFile(partial) as packed:
        assert all('\\' not in name and '..' not in name.split('/') for name in packed.namelist())
        assert packed.testzip() is None
        with packed.open(prefix + '/image/init_boot.img') as stream:
            assert hashlib.file_digest(stream, 'sha256').hexdigest() == expected
    partial.rename(archive)
    digest = sha(archive)
    archive.with_suffix('.zip.sha256').write_text(digest + '  ' + archive.name + '\n')
    result = {'directory': str(final), 'zip': str(archive), 'zip_bytes': archive.stat().st_size,
              'zip_sha256': digest, 'init_boot_sha256': expected,
              'super_sha256': metadata['image/super.img']['sha256'],
              'changed_payloads': sorted(changes), 'device_boot_verified': False}
    (root / 'BUILD_RESULT_stock-initboot.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result, ensure_ascii=False, indent=2), flush=True)


if __name__ == '__main__':
    main()
