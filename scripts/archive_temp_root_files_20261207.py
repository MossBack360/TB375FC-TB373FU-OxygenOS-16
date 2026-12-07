"""Archive selected inactive top-level files. Does not delete originals."""
from pathlib import Path
import hashlib
import json
import re
import zipfile

root = Path(r'C:\Users\GY\Documents\GitHub\temp')
dest = Path(r'E:\OxygenOS_legacy_archives\C-temp-root-files-20261207')
assert not dest.exists()
pattern = re.compile(r'^(pip[-_]|fixo-pip-|chrome_pip_|freeform[-_]|handle-mosaic|Direct|EntranceServiceManager|InvokeEntranceService|build_ai_search|build_mindpilot|make_ai_zip|patch_oplus_services_aimemory|patch_panorama_tablet_gate|inspect_card_dbs|fixo-ai-ui)')
extra = {'perfetto_analysis_report.md', 'circle-to-search-confirmed-2026-09-20.md', 'ROLLBACK_STATE_2026-09-14.md'}
selected = sorted(p for p in root.iterdir() if p.is_file() and (pattern.match(p.name) or p.name in extra))
assert selected
files = []
for path in selected:
    info = path.lstat()
    assert path.parent == root and not path.is_symlink() and not getattr(info, 'st_file_attributes', 0) & 0x400
    assert path.suffix.lower() not in {'.jks', '.key', '.pem', '.apk', '.jar', '.so', '.img'}
    files.append({'name': path.name, 'bytes': info.st_size, 'mtime_ns': info.st_mtime_ns})
dest.mkdir(parents=True)
manifest = {'source': str(root), 'files': files, 'description': 'Old PiP/gesture test evidence and retired AI scripts; preserve filenames for restoration'}
data = json.dumps(manifest, ensure_ascii=False, indent=2) + '\n'
(dest / 'selection.json').write_text(data, encoding='utf-8')
archive = dest / 'C-temp-root-legacy-files-2026-12-07.zip'
with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=1, allowZip64=True) as z:
    for path in selected:
        z.write(path, path.name, compress_type=zipfile.ZIP_STORED if path.suffix.lower() == '.mp4' else zipfile.ZIP_DEFLATED)
    z.writestr('ARCHIVE_MANIFEST.json', data)
with zipfile.ZipFile(archive) as z:
    assert set(z.namelist()) == {p.name for p in selected} | {'ARCHIVE_MANIFEST.json'}
    assert all('\\' not in name for name in z.namelist())
    assert z.testzip() is None
    for row in files:
        assert z.getinfo(row['name']).file_size == row['bytes']
digest = hashlib.sha256()
with archive.open('rb') as stream:
    for block in iter(lambda: stream.read(4*1024*1024), b''):
        digest.update(block)
archive.with_suffix('.zip.sha256').write_text(digest.hexdigest()+'  '+archive.name+'\n')
result = {'archive': str(archive), 'files': len(files), 'source_bytes': sum(r['bytes'] for r in files),
          'zip_bytes': archive.stat().st_size, 'zip_sha256': digest.hexdigest(), 'crc_passed': True,
          'originals_removed': False}
(dest / 'RESULT.json').write_text(json.dumps(result, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
