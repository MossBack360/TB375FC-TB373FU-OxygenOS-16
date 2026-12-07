"""Portable, read-only verification of a generated v9 full SP Flash package."""
from pathlib import Path
from collections import Counter
import argparse
import hashlib
import json
import re
import xml.etree.ElementTree as ET

SELECTED = {
    'super', 'boot_a', 'vendor_boot_a', 'init_boot_a', 'dtbo_a',
    'vbmeta_a', 'vbmeta_system_a', 'vbmeta_vendor_a', 'logo_a',
    'spmfw_a', 'audio_dsp_a', 'pi_img_a', 'dpm_a', 'scp_a', 'ccu_a',
    'vcp_a', 'sspm_a', 'mcupm_a', 'gpueb_a', 'apusys_a', 'mvpu_algo_a',
    'gz_a', 'lk_a', 'tee_a', 'connsys_bt_a', 'connsys_wifi_a', 'connsys_gnss_a',
}


def sha(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for data in iter(lambda: stream.read(4 * 1024 * 1024), b''):
            digest.update(data)
    return digest.hexdigest()


def verify(root, quick=False):
    manifest = json.loads((root / 'package-manifest.json').read_text(encoding='utf-8'))
    image = root / 'image'
    parts = ET.parse(image / 'MT6897_Android_scatter.xml').getroot().findall('.//partition_index')
    assert len(parts) == 172
    selected = Counter(p.findtext('partition_name') for p in parts
                       if p.findtext('is_download') == 'true')
    assert set(selected) == SELECTED and all(n == 2 for n in selected.values()), selected
    assert not SELECTED.intersection({'preloader_a', 'preloader_b', 'userdata', 'efuse',
                                     'lenovocust', 'lenovoraw'})
    for part in parts:
        if part.findtext('is_download') == 'true':
            name = part.findtext('file_name')
            assert name and name != 'NONE' and (image / name).is_file(), name
    text = (image / 'MT6897_Android_scatter.txt').read_text(encoding='utf-8')
    names = re.findall(r'partition_name: ([^\n]+)\n    file_name: [^\n]+\n    is_download: true', text)
    assert Counter(names) == selected
    for name, expected in manifest['scatter_reference_sha256'].items():
        assert sha(image / name) == expected, 'Flash layout changed: ' + name
    assert '<scatter>MT6897_Android_scatter.xml</scatter>' in (image / 'flash.xml').read_text()
    options = (root / 'tool/option.ini').read_text(encoding='utf-8')
    assert 'Download_Only=true' in options
    assert 'Format_All_Download=false' in options and 'Firmware_Upgrade=false' in options
    assert not (root / 'tool/history.ini').exists()
    assert (image / 'super.img').stat().st_size == 9663676416
    layout = json.loads((root / 'build-report/super-layout.json').read_text())
    devices = layout['block_devices']
    assert len(devices) == 1 and int(devices[0]['size']) == 9663676416
    groups = {g['name']: int(g.get('maximum_size', 0)) for g in layout['groups']}
    assert groups['main_a'] == groups['main_b'] == 9661579264
    active = [p for p in layout['partitions'] if int(p.get('size', 0))]
    assert {p['name'] for p in active} == {
        'system_a', 'system_ext_a', 'product_a', 'vendor_a',
        'system_dlkm_a', 'vendor_dlkm_a', 'odm_dlkm_a',
    }
    assert sum(int(p['size']) for p in active) <= groups['main_a']
    roundtrip = json.loads((root / 'build-report/super-roundtrip.json').read_text())
    assert set(roundtrip) == {p['name'] for p in active}
    assert all(roundtrip[p['name']]['roundtrip'] == 'PASS' and
               roundtrip[p['name']]['bytes'] == int(p['size']) for p in active)
    checked = 0
    for name, expected in manifest['files'].items():
        assert '\\' not in name and '..' not in name.split('/') and not name.startswith('/')
        path = root / name
        assert path.is_file() and path.stat().st_size == expected['size'], name
        if not quick or name != 'image/super.img':
            assert sha(path) == expected['sha256'], 'Hash mismatch: ' + name
        checked += 1
    for name, expected in manifest['unchanged_reference_images'].items():
        assert manifest['files']['image/' + name]['sha256'] == expected
    print(f'PASS: {checked} files; 27 A-slot selections; Download Only; unchanged flash layout.')
    print('Super SHA-256: ' + manifest['files']['image/super.img']['sha256'])
    print('Device first-boot verification: pending (test build).')
    if quick:
        print('Quick mode skipped re-reading super contents; run without --quick for full hashes.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--quick', action='store_true')
    args = parser.parse_args()
    verify(Path(__file__).resolve().parent, args.quick)
