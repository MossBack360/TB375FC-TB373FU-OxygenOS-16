from pathlib import Path
import hashlib
import json
import xml.etree.ElementTree as ET
import zipfile

t=Path('/home/gy/fixo-rom/v10-stage-20261208')
b=Path('/home/gy/fixo-rom/v9-stage-20261206')
o=Path('/tmp/fixo-rom-source/v10-build')
feature='oplus.software.radio.hfp_comm_shared_support'
enabled=[];disabled=[];script_hits=[]
for part in t.iterdir():
    if not part.is_dir():continue
    fs=part/part.name
    for folder in [fs/'etc/extension',fs/'my_product/etc/extension',fs/'my_region/etc/extension',fs/'my_stock/etc/extension']:
        for p in folder.glob('*.xml') if folder.exists() else []:
            try:root=ET.parse(p).getroot()
            except ET.ParseError:continue
            for e in root.iter():
                if e.attrib.get('name') == feature:
                    (disabled if e.tag=='unavailable-oplus-feature' else enabled).append(str(p.relative_to(t)))
    for folder in [fs/'system/etc/fixo',fs/'system/etc/init']:
        for p in folder.glob('*') if folder.exists() else []:
            if not p.is_file():continue
            try:text=p.read_text()
            except UnicodeError:continue
            for line in text.splitlines():
                if any(k in line.lower() for k in ['iphone','hfp','pbap','dialer','sms']):script_hits.append((str(p.relative_to(t)),line))
assert not enabled and len(disabled)==1
assert not (t/'system_a/system_a/system/etc/init/fixo-iphone-orientation.rc').exists()
assert not any('setprop bluetooth.profile.hfp.hf.enabled' in line for _,line in script_hits)
jar=t/'system_ext_a/system_ext_a/framework/oplus-telephony-common.jar'
with zipfile.ZipFile(jar) as z:
    assert z.testzip() is None and b'Lcom/fixo/rom/SmsSender;' not in z.read('classes.dex')
# Demonstrate the source baseline and all other existing files remain untouched.
changes=json.loads((o/'iphone-revert-manifest.json').read_text())
changed={r['path'] for r in changes}
if (o/'device-name-manifest.json').exists():
    changed.update(r['path'] for r in json.loads((o/'device-name-manifest.json').read_text())['changes'])
checked=0
for part in t.iterdir():
    if not part.is_dir():continue
    for p in part.rglob('*'):
        if p.is_file() and str(p.relative_to(t)) not in changed:
            source=b/p.relative_to(t)
            assert source.exists() and p.samefile(source),p
            checked+=1
result={'feature_enabled_locations':enabled,'feature_unavailable_locations':disabled,
        'untouched_file_hardlink_identity_checks':checked,'boot_script_related_lines':script_hits,
        'sms_helper_absent':True,'device_tested':False,'images_built':False}
(o/'validation.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
