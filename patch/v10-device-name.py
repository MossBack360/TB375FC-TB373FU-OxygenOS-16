"""Offline v10 display-name update; no device connection or product spoof changes."""
from pathlib import Path
import hashlib
import json
import os

tree=Path('/home/gy/fixo-rom/v10-stage-20261208')
out=Path('/tmp/fixo-rom-source/v10-build')
old='Lenovo Xiaoxin Pad Pro 12.7'
new='Lenovo Idea Tab Pro'
assert tree.is_dir() and len(new)<=32
changes=[]
for part in tree.iterdir():
    if not part.is_dir():continue
    fs=part/part.name
    files=list(fs.glob('build.prop'))+list(fs.glob('*/build.prop'))
    for folder in [fs/'system/etc/fixo',fs/'system/etc/init']:
        if folder.exists():files += [p for p in folder.iterdir() if p.is_file() and p.suffix in {'.sh','.rc'}]
    for p in files:
        text=p.read_text()
        if old not in text:continue
        before=hashlib.sha256(p.read_bytes()).hexdigest()
        # Exact display label only; ro.product.name/device/board remain untouched.
        updated=text.replace(old,new)
        temp=p.with_name(p.name+'.model-new')
        temp.write_text(updated);temp.chmod(p.stat().st_mode & 0o777);os.replace(temp,p)
        rel=p.relative_to(tree)
        dest=out/'staged-overrides'/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(p.read_bytes())
        changes.append({'path':str(rel),'before':before,'after':hashlib.sha256(p.read_bytes()).hexdigest()})
assert changes
(out/'device-name-manifest.json').write_text(json.dumps({'display_name':new,'changes':changes,
    'user_custom_device_name_not_overwritten':True,'device_touched':False},indent=2)+'\n')
print(json.dumps({'name':new,'characters':len(new),'changes':changes},indent=2))
