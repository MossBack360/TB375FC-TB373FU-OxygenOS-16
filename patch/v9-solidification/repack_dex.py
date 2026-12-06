from pathlib import Path
import zipfile,io,struct,hashlib,json,subprocess
w=Path(r'C:\Users\GY\Documents\GitHub\temp\v9-solidification-20261206')
def h(b):return hashlib.sha256(b).hexdigest()
def repack(base,out,replacements):
 raw=base.read_bytes();buf=io.BytesIO()
 with zipfile.ZipFile(base) as z,zipfile.ZipFile(buf,'w') as dest:
  assert set(replacements)<=set(z.namelist())
  for info in z.infolist():dest.writestr(info,replacements.get(info.filename,z.read(info.filename)))
 data=buf.getvalue()
 if base.suffix=='.apk':
  unaligned=out.with_suffix('.unaligned');aligned=out.with_suffix('.aligned')
  unaligned.write_bytes(data)
  subprocess.run([r'C:\Android\build-tools\36.0.0\zipalign.exe','-f','-P','16','4',str(unaligned),str(aligned)],check=True)
  data=aligned.read_bytes()
 # Preserve original signer metadata for the existing ROM scan arrangement.
 # This does NOT make the edited APK cryptographically valid.
 eocd=raw.rfind(b'PK\x05\x06');cd=struct.unpack_from('<I',raw,eocd+16)[0]
 if raw[cd-16:cd]==b'APK Sig Block 42':
  size=struct.unpack_from('<Q',raw,cd-24)[0];block=raw[cd-size-8:cd]
  end=data.rfind(b'PK\x05\x06');off=struct.unpack_from('<I',data,end+16)[0]
  data=bytearray(data[:off]+block+data[off:]);struct.pack_into('<I',data,end+len(block)+16,off+len(block))
 out.write_bytes(data)
 with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as b:
  assert a.namelist()==b.namelist()
  changed=[n for n in a.namelist() if a.read(n)!=b.read(n)]
  assert set(changed)==set(replacements),(base,changed)
 return dict(base_sha256=h(raw),result_sha256=h(data),changed_entries=changed,signature_note='APK edits require existing ROM package-manager integration; retained signer metadata is not a valid new signature')
items=[('telephony.jar','telephony-v9.jar',{'classes.dex':'telephony-patched.dex'},'system_ext_a/system_ext_a/framework/oplus-telephony-common.jar'),('services.jar','oplus-services-v9.jar',{'classes2.dex':'services-patched.dex'},'system_a/system_a/system/framework/oplus-services.jar'),('systemui.apk','SystemUI-v9.apk',{'classes6.dex':'systemui-patched.dex'},'system_ext_a/system_ext_a/priv-app/SystemUI/SystemUI.apk'),('launcher.apk','OplusLauncher-v9.apk',{'classes3.dex':'launcher-patched3.dex','classes4.dex':'launcher-patched4.dex'},'system_ext_a/system_ext_a/priv-app/OplusLauncher/OplusLauncher.apk')]
results=[]
for base,out,mapping,target in items:
 r=repack(w/base,w/out,{n:(w/p).read_bytes() for n,p in mapping.items()});r.update(output=out,target=target);results.append(r)
(w/'dex-patch-manifest.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
