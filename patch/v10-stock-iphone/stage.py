"""Offline-only v10 staging: revert iPhone adaptations, retain Android sharing."""
from pathlib import Path
import hashlib
import json
import os
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile

base = Path('/home/gy/fixo-rom/v9-stage-20261206')
tree = Path('/home/gy/fixo-rom/v10-stage-20261208')
rom = Path('/tmp/fixo-rom-source')
out = rom/'v10-build'
snap = Path('/mnt/c/Users/GY/Documents/GitHub/temp/v9-solidification-20261206')
glo = Path('/mnt/c/Users/GY/Documents/GitHub/globalColorOs/work/OxygenOS_GLO/filesystems')
key = 'oplus.software.radio.hfp_comm_shared_support'
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
assert base.is_dir() and not tree.exists() and not out.exists()
assert sha(snap/'telephony.jar') == '853d5741aff3b73579728e730dd205fe5923c9c58e3598adc3cb12da5c1f8f70'
assert sha(base/'system_ext_a/system_ext_a/framework/oplus-telephony-common.jar') == '4c7ea09bde16973aeb99c331a8e88cc688574b548f793f790521684f9b7e6e9e'
region_ref = glo/'my_region/my_region/etc/extension/com.oplus.oplus-feature.xml'
assert any(e.tag == 'unavailable-oplus-feature' and e.attrib.get('name') == key for e in ET.parse(region_ref).getroot())
subprocess.run(['cp','-al',str(base),str(tree)],check=True)
out.mkdir()
shutil.copytree(rom/'v9-build/filesystems',out/'filesystems')
changes=[]
def put(relative, data, reason):
    target=tree/relative
    previous=sha(target) if target.exists() else None
    mode=target.stat().st_mode & 0o777 if target.exists() else 0o644
    target.parent.mkdir(parents=True,exist_ok=True)
    tmp=target.with_name(target.name+'.v10-new')
    tmp.write_bytes(data);tmp.chmod(mode);os.replace(tmp,target)
    changes.append(dict(path=relative,before=previous,after=sha(target),reason=reason))

# The exact pre-iPhone-SMS baseline keeps the separate Android virtual-RIL repair.
put('system_ext_a/system_ext_a/framework/oplus-telephony-common.jar',(snap/'telephony.jar').read_bytes(),
    'Remove native SmsSender contact lookup; restore exact pre-SMS-patch framework')
for relative in ['system_a/system_a/my_product/etc/extension/com.oplus.oplus-feature.xml',
                 'system_a/system_a/my_region/etc/extension/com.oplus.oplus-feature.xml']:
    target=tree/relative
    text=target.read_text()
    import re
    text=re.sub(r'^.*<(?:unavailable-oplus-feature|oplus-feature)\s+name="'+re.escape(key)+r'"\s*/>[^\n]*\n?', '', text, flags=re.M)
    if '/my_region/' in relative:
        index=text.rfind('</')
        assert index >= 0
        text=text[:index]+'    <unavailable-oplus-feature name="'+key+'"/>\n'+text[index:]
    ET.fromstring(text)
    put(relative,text.encode(),'Restore original GLO iPhone feature-disabled gate; preserve other features')

props=['bluetooth.profile.hfp.hf.enabled','bluetooth.profile.pbap.iphone','bluetooth.profile.pbap.client.enabled']
reference_props={}
for part in glo.iterdir():
    if not part.is_dir():continue
    for p in list(part.glob('*/build.prop'))+list(part.glob('*/*/build.prop')):
        for line in p.read_text(errors='replace').splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                name,value=line.split('=',1)
                if name in props:reference_props[name]=value
for part in tree.iterdir():
    if not part.is_dir():continue
    fs=part/part.name
    for p in list(fs.glob('build.prop'))+list(fs.glob('*/build.prop')):
        text=p.read_text()
        if not any(line.startswith(k+'=') for k in props for line in text.splitlines()):continue
        result=[]
        for line in text.splitlines():
            name=line.split('=',1)[0]
            if name in props:
                if name in reference_props:result.append(name+'='+reference_props[name])
            else:result.append(line)
        put(str(p.relative_to(tree)),('\n'.join(result)+'\n').encode(),'Restore GLO defaults for iPhone client-specific properties')

relative='system_a/system_a/system/etc/init/fixo-iphone-orientation.rc'
p=tree/relative
assert p.is_file()
changes.append(dict(path=relative,before=sha(p),after=None,reason='Remove iPhone-only orientation compatibility service'))
p.unlink() # Only the newly cloned v10 entry; v9 inode remains intact.
for p in (out/'filesystems/system_a/config').glob('*'):
    if not p.is_file():continue
    try:text=p.read_text()
    except UnicodeError:continue
    if 'fixo-iphone-orientation' in text:
        p.write_text(''.join(line for line in text.splitlines(keepends=True) if 'fixo-iphone-orientation' not in line))

bt=tree/'system_ext_a/system_ext_a/framework/oplus_bluetooth_common_ext.jar'
assert sha(bt)==sha(snap/'bt_ext.jar')=='df8321c652380ceee3a8bed45aa076281a4ae4b16b4d37763c2d15e30bb58ddd'
with zipfile.ZipFile(tree/'system_ext_a/system_ext_a/framework/oplus-telephony-common.jar') as z:
    assert b'Lcom/fixo/rom/SmsSender;' not in z.read('classes.dex')
for k in ['oplus.software.radio.virtualmodem_support','oplus.software.radio.virtualmodem_cellinfo']:
    assert k in (tree/'system_a/system_a/my_product/etc/extension/com.oplus.oplus-feature.xml').read_text()
assert sha(base/'system_ext_a/system_ext_a/framework/oplus-telephony-common.jar')=='4c7ea09bde16973aeb99c331a8e88cc688574b548f793f790521684f9b7e6e9e'
for change in changes:
    path=tree/change['path']
    if path.is_file():
        copy=out/'staged-overrides'/change['path']
        copy.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(path,copy)
policy={'exclude_optional_filename_patterns':['fixo-hfp-pcm-bridge*','iphone-bluetooth-compat*','fixo-iphone-sms-contact*'],
        'do_not_merge_pending_native_hfp':True,'keep_android_communication_sharing':True,
        'do_not_wipe_user_contacts_or_messages':True,'no_device_operations_performed':True,
        'stock_iphone_gate_reference':str(region_ref),'glo_client_properties':reference_props}
(out/'PACKAGING_POLICY.json').write_text(json.dumps(policy,indent=2)+'\n')
(out/'iphone-revert-manifest.json').write_text(json.dumps(changes,indent=2)+'\n')
(out/'TREE_LOCATION.txt').write_text(str(tree)+'\nIndependent v10 hardlink clone; atomic replacements. No images built.\n')
print(json.dumps({'tree':str(tree),'files_changed':len(changes),'properties_reference':reference_props,
                  'iphone_gate_disabled':True,'native_sms_lookup_removed':True,'v9_unchanged':True,
                  'device_touched':False,'images_built':False},indent=2))
