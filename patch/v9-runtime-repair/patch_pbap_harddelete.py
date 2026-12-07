"""PBAP cache is a sync-owned ephemeral account: remove old rows, not tombstones."""
from pathlib import Path
import subprocess,hashlib
r=Path(__file__).resolve().parent
p=r/'bluetooth-smali/com/android/bluetooth/pbapclient/PbapClientConnectionHandler.smali'
s=p.read_text(encoding='utf-8')
start=s.index('.method private fixoPreparePhonebook()Z')
body=s[start:]
old='    sget-object v4, Landroid/provider/ContactsContract$RawContacts;->CONTENT_URI:Landroid/net/Uri;'
assert body.count(old)==1
new='''    const-string v4, "content://com.android.contacts/raw_contacts?caller_is_syncadapter=true"
    invoke-static {v4}, Landroid/net/Uri;->parse(Ljava/lang/String;)Landroid/net/Uri;
    move-result-object v4'''
s=s[:start]+body.replace(old,new,1)
assert 'account_name=? AND account_type=?' in s[start:]
p.write_text(s,encoding='utf-8')
out=r/'bluetooth-pbap-refresh-v0.3.dex'; assert not out.exists()
subprocess.run(['java','-Xmx4g','-cp',str(r)+';E:/工程/github/xiaoxin Oxygen/fixO/tools/apktool_3.0.3.jar','DexEdit','encode',str(r/'bluetooth-smali'),str(out),str(r/'bluetooth-original.dex')],check=True)
print(hashlib.sha256(out.read_bytes()).hexdigest())
