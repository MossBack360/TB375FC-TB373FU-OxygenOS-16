from pathlib import Path
import xml.etree.ElementTree as ET,zipfile,hashlib,re,argparse
parser=argparse.ArgumentParser()
parser.add_argument('--work-dir',default=str(Path(__file__).parent))
parser.add_argument('--global-config',default=r'C:\Users\GY\Documents\GitHub\globalColorOs\work\OxygenOS_GLO\filesystems\my_region\my_region\etc\extension\com.oplus.app-features.xml')
args=parser.parse_args()
r=Path(args.work_dir).resolve()
g=Path(args.global_config)
baseline=(r/'app-features-original.xml').read_bytes()
text=baseline.decode('utf8')
original={x.get('name'):ET.tostring(x,encoding='unicode').strip() for x in ET.fromstring(text)}
global_entries={x.get('name'):x for x in ET.parse(g).getroot()}
keys=['com.android.settings.in_version','com.android.settings.app_member_rcc_url','com.oneplus.membership.url_host','com.oneplus.membership.web_url_host','com.oneplus.membership.account.url_host','com.oplus.tzupdate.timezone_url','com.oplus.weather.service.weather_host']
for name in keys:
 pattern=r'^[ \t]*<app_feature\b[^>]*\bname="'+re.escape(name)+r'"[^>]*?/>[ \t]*\r?\n?'
 text,n=re.subn(pattern,'',text,flags=re.M)
 assert n in (0,1),(name,n)
 if name in global_entries:
  entry=ET.tostring(global_entries[name],encoding='unicode').strip()
  end=text.rfind('</');assert end>=0
  text=text[:end]+'\t'+entry+'\n'+text[end:]
now={x.get('name'):ET.tostring(x,encoding='unicode').strip() for x in ET.fromstring(text)}
assert all(now.get(k)==v for k,v in original.items() if k not in keys)
props='ro.oplus.image.my_region.type=ROW_all\nro.oplus.image.my_region.version_name=1EP0000\nro.oplus.pipeline.region=ROW\nro.oplus.pipeline_key=ROW\nro.vendor.oplus.regionmark=ROW\nro.oem.key1=ROW\n'
expected=hashlib.sha256(baseline).hexdigest()
post=f'''#!/system/bin/sh
MODDIR=${{0%/*}}
TARGET=/my_region/etc/extension/com.oplus.app-features.xml
exec >"$MODDIR/runtime.log" 2>&1
SUM=$(sha256sum "$TARGET")
SUM=${{SUM%% *}}
if [ "$SUM" != "{expected}" ]; then
 echo "Region config changed: $SUM; bind skipped"
 exit 1
fi
chcon u:object_r:system_file:s0 "$MODDIR/payload/app-features.xml"
mount -o bind "$MODDIR/payload/app-features.xml" "$TARGET" || exit 1
echo "Applied original global/EU account endpoints; India-only Settings flag removed"
sha256sum "$TARGET"
'''
payload={
 'module.prop':'id=fixo_region_row_trial\nname=国际版账号与地区配置修复\nversion=0.2-test\nversionCode=2\nauthor=MossBack360\ndescription=Restore ROW identity and stock EU account/weather configuration; preserve locale and other features.\n',
 'system.prop':props,
 'post-fs-data.sh':post,
 'customize.sh':'set_perm_recursive "$MODPATH" 0 0 0755 0644\n',
 'payload/app-features.xml':text,
}
out=r/'international-region-account-v0.2-test.zip'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
 for name,value in payload.items():z.writestr(name,value.encode('utf8'))
with zipfile.ZipFile(out) as z:assert all('\\' not in n for n in z.namelist())
(r/'app-features-patched.xml').write_text(text,encoding='utf8')
print(out,hashlib.sha256(out.read_bytes()).hexdigest(),'config',hashlib.sha256(text.encode()).hexdigest())
