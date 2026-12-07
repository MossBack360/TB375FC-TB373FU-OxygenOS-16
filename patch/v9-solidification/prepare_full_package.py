"""Create the incomplete full-package skeleton without copying v8's super."""
from pathlib import Path
import argparse
import hashlib
import os
import shutil
import zipfile


def copy_payload(source, target):
    source, target = Path(source), Path(target)
    if source.parent.name == 'image' and source.suffix.lower() == '.img':
        os.link(source, target)  # Unchanged immutable images on the same volume.
        return str(target)
    return shutil.copy2(source, target)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--rom-root', type=Path, required=True)
    parser.add_argument('--hfp-module', type=Path, required=True)
    parser.add_argument('--hfp-hook', type=Path, required=True)
    parser.add_argument('--vector', type=Path, required=True)
    parser.add_argument('--charging-module', type=Path, required=True)
    parser.add_argument('--fastcharge-hook', type=Path, required=True)
    args = parser.parse_args()
    source = args.rom_root / 'v9-build/full-package-2026-12-07-stock-initboot'
    dest = args.rom_root / 'v9-build/full-package-2026-12-06.building'
    assert source.is_dir() and not dest.exists()

    def ignore(folder, names):
        folder = Path(folder)
        if folder == source:
            return [n for n in names if n in {
                'verify_package.py', 'prepare_scatter.py', '刷回说明.txt',
            }]
        if folder == source / 'image':
            return [n for n in names if n in {'super.img', 'super.img.sha256'}]
        if folder == source / 'tool':
            return [n for n in names if n == 'history.ini']
        return []

    shutil.copytree(source, dest, copy_function=copy_payload, ignore=ignore)
    (dest / '.PACKAGE_INCOMPLETE').write_text(
        'Build in progress. Missing v9 super until assembly/validation completes.\n')
    here = Path(__file__).parent
    shutil.copy2(here / 'verify_full_package.py', dest / 'verify_package.py')
    shutil.copy2(here / 'PACKAGE_README.txt', dest / '刷机说明.txt')
    extras = {
        'optional-fixes/01-magisk/fixo-hfp-pcm-bridge-v0.2.zip': args.hfp_module,
        'optional-fixes/01-magisk/fixo-charge-protection-v0.8.zip': args.charging_module,
        'optional-fixes/02-lsposed/iphone-bluetooth-compat-original.apk': args.hfp_hook,
        'optional-fixes/02-lsposed/fixo-fastcharge-hook-v0.1.apk': args.fastcharge_hook,
        'optional-fixes/03-framework/Vector-v2.2-3080-Release.zip': args.vector,
    }
    assert hashlib.sha256(args.hfp_module.read_bytes()).hexdigest() == \
        '4c922653d51f0aee9405f10360553456473c6d284e59a83bbf4075b49c82e34b'
    assert hashlib.sha256(args.charging_module.read_bytes()).hexdigest() == \
        '4371a293d24d833880c250b9427db3fbed27c4c2bfe697f332c833ca2dfd0453'
    for relative, path in extras.items():
        assert path.is_file(), path
        with zipfile.ZipFile(path) as archive:
            assert archive.testzip() is None
            assert all('\\' not in n and '..' not in n.split('/') for n in archive.namelist())
        target = dest / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)
    (dest / 'optional-fixes/02-lsposed/作用域.txt').write_text(
        'iphone-bluetooth-compat-original.apk：蓝牙、系统框架。'
        '这是先前保存的兼容 APK，不是本轮失败的桥接 v0.10。\n'
        'fixo-fastcharge-hook-v0.1.apk：系统框架。\n'
        '保留关闭 persist.fixo.hfp_mode3_trial；不要安装本轮其他音频试验。\n',
        encoding='utf-8')
    print(dest)
    print('Prepared incomplete skeleton; v8 super intentionally excluded.')


if __name__ == '__main__':
    main()
