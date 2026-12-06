from pathlib import Path
import json,os,shutil,hashlib
w=Path('/mnt/c/Users/GY/Documents/GitHub/temp/v9-solidification-20261206');t=Path('/tmp/fixo-v9-stage-20261206');o=Path('/tmp/fixo-rom-source/v9-build')
# Make the tested background watcher own the init service lifetime.
p=t/'system_a/system_a/system/etc/fixo/charger-watch.sh';s=p.read_text();s=s.replace('    mkdir -p "$logdir" || exit 0','    [ -d "$logdir" ] || exit 1');assert s.endswith(') </dev/null >/dev/null 2>&1 &\nexit 0\n');s=s.removesuffix(') </dev/null >/dev/null 2>&1 &\nexit 0\n')+') </dev/null\n';n=p.with_suffix('.v9-tmp');n.write_text(s);n.chmod(0o755);os.replace(n,p)
p=t/'system_a/system_a/system/etc/init/fixo-charger.rc';s=p.read_text();s=s.replace('on charger\n','on charger\n    mkdir /dev/fixo-charger 0700 root root\n    restorecon_recursive /dev/fixo-charger\n');n=p.with_suffix('.v9-tmp');n.write_text(s);n.chmod(0o644);os.replace(n,p)
# Native HFP assets remain reviewable outside the active tree until SELinux/startup migration is checked.
d=o/'pending-native/hfp';d.mkdir(parents=True,exist_ok=True)
shutil.copytree(w/'modules/fixo_hfp_pcm_bridge',d/'tested-module',dirs_exist_ok=True)
for src in [w.parent/'hfp-auto-build/HfpAutoBridge.java',Path('/tmp/fixo-project/patch/iphone-hfp-audio-hook/app/src/main/java/dev/mossback360/fixo/iphonehfp/ModuleMain.java')]:
 assert src.stat().st_size>0;shutil.copy2(src,d/src.name)
# iPhone package-specific orientation: native oneshot, no Launcher/SystemUI patch.
rc='''on property:sys.boot_completed=1
    start fixo_iphone_orientation

service fixo_iphone_orientation /system/bin/am compat enable OVERRIDE_ANY_ORIENTATION_TO_USER com.oplus.linker
    class late_start
    disabled
    user root
    group root system shell
    seclabel u:r:shell:s0
    oneshot
'''
p=t/'system_a/system_a/system/etc/init/fixo-iphone-orientation.rc';p.write_text(rc);p.chmod(0o644)
# Exact path metadata for the new static overlay and init entry.
entries=[('product_a','product_a/overlay/FixOFluidCapsuleHeight.apk','0 0 0644','/product_a/overlay/FixOFluidCapsuleHeight\\.apk','u:object_r:system_file:s0'),('system_a','system_a/system/etc/init/fixo-iphone-orientation.rc','0 0 0644','/system_a/system/etc/init/fixo-iphone-orientation\\.rc','u:object_r:system_file:s0')]
for part,path,perms,pattern,context in entries:
 c=o/'filesystems'/part/'config';f=c/(part+'_fs_config');s=f.read_text();
 if not any(l.split(' ')[0]==path for l in s.splitlines()):f.write_text(s.rstrip()+'\n'+path+' '+perms+'\n')
 for f in c.glob(part+'_file_contexts*'):
  s=f.read_text()
  if pattern not in s:f.write_text(s.rstrip()+'\n'+pattern+' '+context+'\n')
print('Native watcher lifecycle and new-file metadata updated; HFP migration payload preserved outside active tree.')
