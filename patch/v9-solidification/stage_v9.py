锘縡rom pathlib import Path
import hashlib,json,os,shutil,subprocess,zipfile
ROOT=Path('/tmp/fixo-project')
ROM=Path('/tmp/fixo-rom-source')
BASE=Path('/tmp/fixo-v8-repair-20261205')
TREE=Path('/tmp/fixo-v9-stage-20261206')
OUT=ROM/'v9-build'
SNAP=Path('/mnt/c/Users/GY/Documents/GitHub/temp/v9-solidification-20261206')
assert BASE.is_dir()
OUT.mkdir(exist_ok=True)
assert not TREE.exists(), 'Initial stage requires a new v9 tree; do not overwrite a staged tree'
subprocess.run(['cp','-al',str(BASE),str(TREE)],check=True)
for part in ['system_a','system_ext_a','product_a']:
 dest=OUT/'filesystems'/part/'config'
 if not dest.exists():shutil.copytree(ROM/'v8-build/filesystems'/part/'config',dest)
manifest=[]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def put(rel,data,source,mode=None):
 target=TREE/rel;target.parent.mkdir(parents=True,exist_ok=True)
 before=sha(target) if target.exists() else None
 tmp=target.with_name(target.name+'.v9-tmp');tmp.write_bytes(data)
 os.chmod(tmp,mode or (target.stat().st_mode&0o777 if target.exists() else 0o644));os.replace(tmp,target)
 manifest.append(dict(path=rel,before=before,after=sha(target),source=source,status='staged-not-boot-tested'))
def archive(folder):
 files=list((ROOT/'out'/folder).glob('*.zip'));assert len(files)==1,files
 return files[0]
def extract(folder,mapping):
 p=archive(folder)
 with zipfile.ZipFile(p) as z:
  assert all('\\' not in n for n in z.namelist())
  for entry,dest in mapping.items():put(dest,z.read(entry),str(p)+':'+entry,0o755 if '/bin/' in dest else None)
extract('about-card-oos-v0.3-2026-12-05',{'system/product/overlay/FixOAboutCardOverlay.apk':'product_a/product_a/overlay/FixOAboutCardOverlay.apk'})
extract('fluid-capsule-height-v0.2-2026-12-05',{'system/product/overlay/FixOFluidCapsuleHeight.apk':'product_a/product_a/overlay/FixOFluidCapsuleHeight.apk'})
extract('charger-skip-secondary-first-blank-v0.8-2026-12-06',{'system/bin/charger':'system_a/system_a/system/bin/charger','system/bin/charger_drm_blank':'system_a/system_a/system/bin/charger_drm_blank'})
extract('charger-frontend-no-percent-v0.2-2026-12-06',{'system/product/etc/res/images/charger/battery_scale.png':'product_a/product_a/etc/res/images/charger/battery_scale.png','system/product/etc/res/values/charger/animation.txt':'product_a/product_a/etc/res/values/charger/animation.txt'})
mods=SNAP/'modules'
region=mods/'fixo_region_row_trial'
put('system_a/system_a/my_region/etc/extension/com.oplus.app-features.xml',(region/'payload/app-features.xml').read_bytes(),'live confirmed ROW module')
vc=mods/'fixo_virtualcomm_backend'
for src,dest in [('system/etc/sysconfig/wifi-only-tablet.xml','system_a/system_a/system/etc/sysconfig/wifi-only-tablet.xml'),('system/product/overlay/FixOVirtualCommCapabilityV2.apk','product_a/product_a/overlay/FixOVirtualCommCapabilityV2.apk'),('system/system_ext/framework/oplus-telephony-common.jar','system_ext_a/system_ext_a/framework/oplus-telephony-common.jar')]:
 put(dest,(vc/src).read_bytes(),'live confirmed virtualcomm module:'+src)
# Merge only missing static feature gates, preserving unrelated entries.
p='system_a/system_a/my_product/etc/extension/com.oplus.oplus-feature.xml'
s=(TREE/p).read_text()
features=['oplus.software.wms.panorama_work_station','oplus.software.directservice.finger_flashnotes_enable','oplus.software.radio.virtualmodem_wifinetwork_support','oplus.software.radio.virtualmodem_support','oplus.software.radio.virtualmodem_cellinfo','oplus.software.radio.hfp_comm_shared_support']
import xml.etree.ElementTree as ET
ET.fromstring(s)
end=s.rfind('</');assert end>=0
missing=[x for x in features if x not in s]
if missing:s=s[:end]+''.join('    <oplus-feature name="'+x+'"/>\n' for x in missing)+s[end:]
ET.fromstring(s);put(p,s.encode(),'feature merge from virtualcomm v1.6')
# Properties belong to the partition owning the existing property, or system build.prop.
props={}
for module in [region,vc]:
 for line in (module/'system.prop').read_text().splitlines():
  if line.strip() and not line.lstrip().startswith('#'):
   k,v=line.split('=',1);props[k]=v
propfiles=list(TREE.glob('*_a/*_a/build.prop'))+list((TREE/'system_a/system_a').glob('*/build.prop'))
changes={}
for k,v in props.items():
 owners=[]
 for f in propfiles:
  lines=changes.get(f,f.read_text(errors='strict')).splitlines()
  if any(l.startswith(k+'=') for l in lines):
   changes[f]='\n'.join(k+'='+v if l.startswith(k+'=') else l for l in lines)+'\n';owners.append(f)
 if not owners:
  f=TREE/'system_a/system_a/system/build.prop';s=changes.get(f,f.read_text());changes[f]=s.rstrip()+'\n'+k+'='+v+'\n'
for f,s in changes.items():put(str(f.relative_to(TREE)),s.encode(),'confirmed ROW/HFP properties')
# ZRAM worker conversion must not stop its own native init service.
s=(ROOT/'patch/zui-zram-service-v0.8.sh').read_text().replace('moddir=${0%/*}','moddir=/data/misc/fixo').replace('setprop ctl.stop fixo_zram_writeback','# Native init already owns the single writeback worker.')
s=s.replace('logfile="$moddir/runtime.log"','logfile="$moddir/zram-writeback.log"\nmkdir -p "$moddir"')
put('system_a/system_a/system/etc/fixo/zram-writeback.sh',s.encode(),'v0.8 worker adapted to native init',0o755)
# Keep exact tested watcher logic; move writable state out of Magisk directories.
with zipfile.ZipFile(archive('charger-skip-secondary-first-blank-v0.8-2026-12-06')) as z:s=z.read('post-fs-data.sh').decode()
s=s.replace('MODDIR=${0%/*}','MODDIR=/system').replace('/data/adb/charger-drm-force','/dev/fixo-charger').replace('$MODDIR/system/bin/charger_drm_blank','/system/bin/charger_drm_blank')
put('system_a/system_a/system/etc/fixo/charger-watch.sh',s.encode(),'tested v0.8 watcher, native paths; SELinux review pending',0o755)
(OUT/'staged-files.json').write_text(json.dumps(manifest,indent=2)+'\n')
(OUT/'TREE_LOCATION.txt').write_text(str(TREE)+'\nWSL Linux filesystem, independent v9 hardlink clone. Atomic replacements only. No images built.\n')
print(json.dumps({'tree':str(TREE),'manifest':str(OUT/'staged-files.json'),'files':len(manifest),'missing_features_added':missing},indent=2))
