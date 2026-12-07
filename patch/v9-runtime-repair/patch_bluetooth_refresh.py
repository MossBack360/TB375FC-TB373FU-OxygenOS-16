"""Add account-scoped standard-provider cleanup before a PBAP download."""
from pathlib import Path
import subprocess,hashlib,re,json
r=Path(__file__).resolve().parent
p=r/'bluetooth-smali/com/android/bluetooth/pbapclient/PbapClientConnectionHandler.smali'
s=p.read_text(encoding='utf-8')
assert 'fixoPreparePhonebook' not in s
match=re.search(r'(?ms)^\.method addAccount\(\)Z\n.*?^\.end method',s)
assert match
old=match.group()
assert old.count('    return v5')==2 and '    .locals 8' in old
new=old.replace('    .locals 8','    .locals 9\n\n    move-object v8, p0',1)
new=new.replace('    return v5','    invoke-direct {v8}, Lcom/android/bluetooth/pbapclient/PbapClientConnectionHandler;->fixoPreparePhonebook()Z\n\n    move-result v5\n\n    return v5')
s=s[:match.start()]+new+s[match.end():]
s+='''
.method private fixoPreparePhonebook()Z
    .locals 7
    :try_start_fixo
    const-string v0, "bluetooth.profile.pbap.iphone"
    const/4 v1, 0x1
    invoke-static {v0, v1}, Landroid/os/SystemProperties;->getBoolean(Ljava/lang/String;Z)Z
    move-result v0
    if-nez v0, :fixo_ok
    iget-object v0, p0, Lcom/android/bluetooth/pbapclient/PbapClientConnectionHandler;->mAccount:Landroid/accounts/Account;
    if-eqz v0, :fixo_fail
    const-string v1, "com.android.bluetooth.pbapsink"
    iget-object v2, v0, Landroid/accounts/Account;->type:Ljava/lang/String;
    invoke-virtual {v1, v2}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z
    move-result v1
    if-eqz v1, :fixo_ok
    iget-object v1, p0, Lcom/android/bluetooth/pbapclient/PbapClientConnectionHandler;->mContext:Landroid/content/Context;
    invoke-virtual {v1}, Landroid/content/Context;->getContentResolver()Landroid/content/ContentResolver;
    move-result-object v3
    sget-object v4, Landroid/provider/ContactsContract$RawContacts;->CONTENT_URI:Landroid/net/Uri;
    const-string v5, "account_name=? AND account_type=?"
    const/4 v1, 0x2
    new-array v6, v1, [Ljava/lang/String;
    iget-object v1, v0, Landroid/accounts/Account;->name:Ljava/lang/String;
    const/4 v2, 0x0
    aput-object v1, v6, v2
    iget-object v1, v0, Landroid/accounts/Account;->type:Ljava/lang/String;
    const/4 v2, 0x1
    aput-object v1, v6, v2
    invoke-virtual {v3, v4, v5, v6}, Landroid/content/ContentResolver;->delete(Landroid/net/Uri;Ljava/lang/String;[Ljava/lang/String;)I
    move-result v0
    const-string v1, "FixOPbapRefresh"
    new-instance v2, Ljava/lang/StringBuilder;
    invoke-direct {v2}, Ljava/lang/StringBuilder;-><init>()V
    const-string v3, "cleared imported rows="
    invoke-virtual {v2, v3}, Ljava/lang/StringBuilder;->append(Ljava/lang/String;)Ljava/lang/StringBuilder;
    invoke-virtual {v2, v0}, Ljava/lang/StringBuilder;->append(I)Ljava/lang/StringBuilder;
    invoke-virtual {v2}, Ljava/lang/StringBuilder;->toString()Ljava/lang/String;
    move-result-object v2
    invoke-static {v1, v2}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    :try_end_fixo
    :fixo_ok
    const/4 v0, 0x1
    return v0
    .catch Ljava/lang/RuntimeException; {:try_start_fixo .. :try_end_fixo} :fixo_exception
    :fixo_exception
    move-exception v0
    const-string v1, "FixOPbapRefresh"
    const-string v2, "cleanup failed; download aborted"
    invoke-static {v1, v2, v0}, Landroid/util/Log;->e(Ljava/lang/String;Ljava/lang/String;Ljava/lang/Throwable;)I
    :fixo_fail
    const/4 v0, 0x0
    return v0
.end method
'''
p.write_text(s,encoding='utf-8')
out=r/'bluetooth-pbap-refresh.dex'
assert not out.exists()
subprocess.run(['java','-Xmx4g','-cp',str(r)+';E:/工程/github/xiaoxin Oxygen/fixO/tools/apktool_3.0.3.jar','DexEdit','encode',str(r/'bluetooth-smali'),str(out),str(r/'bluetooth-original.dex')],check=True)
(r/'bluetooth-pbap-dex-manifest.json').write_text(json.dumps({'source_apk':'4e46e43989bdb4605edaca69f6e726e1731a01f4f9abe6966fbcbd635bf033e7','dex_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'scope':'addAccount success paths + account-scoped cleanup helper; no audio methods changed'},indent=2))
print(hashlib.sha256(out.read_bytes()).hexdigest())
