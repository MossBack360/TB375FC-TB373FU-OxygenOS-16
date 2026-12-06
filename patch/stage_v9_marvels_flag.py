from pathlib import Path
from zipfile import ZipFile
import hashlib,json,os,shutil
TREE=Path('/home/gy/fixo-rom/v9-stage-20261206')
OUT=Path('/tmp/fixo-rom-source/v9-build')
ROOT=Path('/tmp/fixo-project')
rel='system_ext_a/system_ext_a/etc/display_brightness_config_common.xml'
p=TREE/rel
before='212961e3f8fce264681f275683971d1e34df43eff58258fb16626c77e60df275'
after='132ebe5bb8d272af0eb51e4695c8dde8d99ad02eb90bbae400cf129b7f32ff63'
with ZipFile(ROOT/'out/auto-brightness-ai-flag-v0.1-2026-12-06/fixo-ai-brightness-v0.1-test.zip') as z:
 data=z.read('system/system_ext/etc/display_brightness_config_common.xml')
assert hashlib.sha256(data).hexdigest()==after
assert hashlib.sha256(data.replace(b'    <MarvelsAIBrightnessSupport>1</MarvelsAIBrightnessSupport>\n',b'')).hexdigest()==before
current=hashlib.sha256(p.read_bytes()).hexdigest();assert current in (before,after)
if current==before:
 tmp=p.with_name(p.name+'.marvels-v9-tmp');tmp.write_bytes(data);tmp.chmod(p.stat().st_mode&0o777);os.replace(tmp,p)
dest=OUT/'staged-overrides'/rel;dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
manifest=OUT/'staged-files.json';rows=json.loads(manifest.read_text())
if not any(row['path']==rel for row in rows):rows.append(dict(path=rel,before=before,after=after,source='Original Marvels feature flag; live model startup and callback mock verified',status='callback-to-display-mock-tested; autonomous prediction quality unverified'))
manifest.write_text(json.dumps(rows,indent=2)+'\n')
assert hashlib.sha256((Path('/tmp/fixo-v8-repair-20261205')/rel).read_bytes()).hexdigest()==before
assert not list(OUT.rglob('*.img'))
print('Staged Marvels flag only; v8 untouched; no images built.')
