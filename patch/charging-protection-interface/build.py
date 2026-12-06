锘縡rom pathlib import Path
import os,subprocess,zipfile,hashlib,shutil
source=Path(__file__).resolve().parent;w=source/'build';w.mkdir(exist_ok=True);shutil.copy2(source/'ChargeProtectionBridge.java',w/'ChargeProtectionBridge.java');j=Path(r'C:\Program Files\Android\Android Studio\jbr\bin');c=w/'classes';c.mkdir(exist_ok=True)
for old in c.glob('*.class'):old.unlink()
subprocess.run([j/'javac.exe','--release','8','-cp',r'C:\Android\platforms\android-30\android.jar','-d',c,w/'ChargeProtectionBridge.java'],check=True)
subprocess.run([j/'jar.exe','cf',w/'classes.jar','-C',c,'.'],check=True);os.environ['JAVA_HOME']=str(j.parent);d=w/'dex';d.mkdir(exist_ok=True)
subprocess.run([r'C:\Android\build-tools\36.0.0\d8.bat','--min-api','26','--output',d,w/'classes.jar'],check=True)
jar=w/'ChargeProtectionBridge.jar'
with zipfile.ZipFile(jar,'w',zipfile.ZIP_DEFLATED) as z:z.write(d/'classes.dex','classes.dex')
mod=w/'module';mod.mkdir(exist_ok=True)
(mod/'ChargeProtectionBridge.jar').write_bytes(jar.read_bytes())
(mod/'module.prop').write_text('id=fixo_charge_protection_bridge\nname=Charging Protection Interface\nversion=0.8-test\nversionCode=8\nauthor=MossBack360\ndescription=Bridge OPlus active protection states to the validated Lenovo charging enable node; event-driven.\n')
(mod/'service.sh').write_text('#!/system/bin/sh\nMODDIR=${0%/*}\nuntil [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done\n[ "$(getprop ro.product.device)" = TB375FC ] || exit 1\n[ -r /sys/class/wt-battery/charging_enabled ] || exit 1\n[ -w /sys/class/wt-battery/charging_enabled ] || exit 1\nrestore_owned() {\n    if [ -f "$MODDIR/owned-stop" ]; then\n        echo 1 > /sys/class/wt-battery/charging_enabled && rm -f "$MODDIR/owned-stop"\n    fi\n}\nchild=\nshutdown() { [ -n "$child" ] && kill -TERM "$child" 2>/dev/null; restore_owned; exit 0; }\ntrap shutdown TERM INT HUP\nexport CLASSPATH="$MODDIR/ChargeProtectionBridge.jar"\necho $$ > "$MODDIR/supervisor.pid"\nwhile :; do\n    app_process /system/bin ChargeProtectionBridge "$MODDIR" >> "$MODDIR/runtime.log" 2>&1 &\n    child=$!\n    echo "$child" > "$MODDIR/worker.pid"\n    wait "$child"\n    restore_owned\n    [ -f "$MODDIR/disable" ] && exit 0\n    sleep 5\ndone\n')
(mod/'customize.sh').write_text('set_perm_recursive "$MODPATH" 0 0 0755 0644\nset_perm "$MODPATH/service.sh" 0 0 0755\n')
(mod/'uninstall.sh').write_text('#!/system/bin/sh\nMODDIR=${0%/*}\nfor name in supervisor worker; do\n    pid=$(cat "$MODDIR/$name.pid" 2>/dev/null)\n    case "$pid" in \'\'|*[!0-9]*) continue;; esac\n    if tr \'\\000\' \' \' < "/proc/$pid/cmdline" 2>/dev/null | grep -q "$MODDIR"; then kill -TERM "$pid" 2>/dev/null; fi\ndone\nif [ -f "$MODDIR/owned-stop" ]; then echo 1 > /sys/class/wt-battery/charging_enabled; fi\n')
for f in mod.iterdir():
 if f.suffix in ['.sh','.prop']:f.write_bytes(f.read_bytes().replace(b'\r\n',b'\n'))
p=w/'fixo-charge-protection-interface-v0.8-test.zip'
with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
 for f in mod.iterdir():z.write(f,f.name)
with zipfile.ZipFile(p) as z:assert all('\\' not in s for s in z.namelist());assert all(b'\r' not in z.read(n) for n in z.namelist() if n.endswith(('.sh','.prop')))
print(p,hashlib.sha256(p.read_bytes()).hexdigest())
