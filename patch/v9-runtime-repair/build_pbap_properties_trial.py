"""Persist only the two tested PBAP properties; leave HFP/audio unchanged."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib
r=Path(__file__).resolve().parent
entries={
 'module.prop':b'id=fixo_v9_pbap_client\nname=FixO v9 iPhone phonebook test\nversion=0.1-test\nversionCode=1\nauthor=MossBack360\ndescription=Enable PBAP Client and standard ContactsProvider phonebook import only.\n',
 'system.prop':b'bluetooth.profile.pbap.client.enabled=true\nbluetooth.profile.pbap.iphone=0\n',
}
p=r/'fixo-v9-pbap-properties-v0.1-test.zip'
assert not p.exists()
with ZipFile(p,'w',ZIP_DEFLATED) as z:
    for n,b in entries.items():
        assert '\\' not in n
        z.writestr(n,b)
with ZipFile(p) as z: assert z.testzip() is None and set(z.namelist())==set(entries)
print(hashlib.sha256(p.read_bytes()).hexdigest())
