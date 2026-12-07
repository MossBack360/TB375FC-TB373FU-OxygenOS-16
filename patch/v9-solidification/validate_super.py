"""Read back every active logical partition from a newly assembled v9 super."""
from pathlib import Path
import hashlib
import json
import subprocess


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def main():
    root = Path('/tmp/fixo-rom-source/v9-build')
    tools = Path('/mnt/c/Users/GY/Documents/GitHub/temp/tools/aosp15_partition_tools/linux_glibc_x86_64')
    image = root / 'package/image/super.img'
    report = root / 'preflight'
    layout_text = subprocess.check_output([str(tools / 'lpdumps'), '-j', str(image)], text=True)
    (report / 'super-layout.json').write_text(layout_text)
    (report / 'super-layout.txt').write_bytes(subprocess.check_output([str(tools / 'lpdumps'), str(image)]))
    layout = json.loads(layout_text)
    expected = {}
    for part in ['system_a', 'system_ext_a', 'product_a', 'vendor_a',
                 'system_dlkm_a', 'vendor_dlkm_a', 'odm_dlkm_a']:
        source = (root / 'rebuilt' if part in {'system_a', 'system_ext_a', 'product_a'}
                  else root.parent / 'v3/super-unpacked') / (part + '.img')
        expected[part] = source
    active = {p['name']: int(p.get('size', 0)) for p in layout['partitions'] if int(p.get('size', 0))}
    assert active == {part: path.stat().st_size for part, path in expected.items()}, active
    assert int(layout['block_devices'][0]['size']) == 9663676416
    dest = Path('/home/gy/fixo-rom/v9-roundtrip-20261207')
    dest.mkdir(exist_ok=False)
    # The E-drive raw image was hashed after copying by assemble_super.sh.
    # Matching that digest lets readback use the local file without DrvFS I/O.
    local = Path('/home/gy/fixo-rom/v9-super-assembly-20261207/super.img')
    assert sha(local) == (root / 'rebuilt/super-v9.sha256').read_text().split()[0]
    subprocess.run([str(tools / 'lpunpack'), str(local), str(dest)], check=True)
    results = {}
    for part, source in expected.items():
        original, extracted = sha(source), sha(dest / (part + '.img'))
        assert original == extracted, part
        results[part] = {'bytes': source.stat().st_size, 'sha256': original, 'roundtrip': 'PASS'}
        print('ROUNDTRIP PASS ' + part, flush=True)
    (report / 'super-roundtrip.json').write_text(json.dumps(results, indent=2) + '\n')


if __name__ == '__main__':
    main()
