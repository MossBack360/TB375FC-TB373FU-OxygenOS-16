from pathlib import Path
import os
T=Path('/tmp/fixo-v9-stage-20261206')
def write(p,s):
 n=p.with_name(p.name+'.v9-tmp');n.write_text(s);n.chmod(p.stat().st_mode&0o777 if p.exists() else 0o644);os.replace(n,p)
p=T/'system_ext_a/system_ext_a/etc/selinux/system_ext_sepolicy.cil';s=p.read_text();s+='''
; FixO v9 private runtime state, not general /dev or /data write access.
(type fixo_runtime_state_file)
(typeattributeset file_type (fixo_runtime_state_file))
(typeattributeset data_file_type (fixo_runtime_state_file))
(allow init fixo_runtime_state_file (dir (create getattr setattr search open read write add_name remove_name relabelto)))
(allow init fixo_runtime_state_file (file (create getattr setattr open read write relabelto)))
(allow charger fixo_runtime_state_file (dir (getattr search open read write add_name remove_name)))
(allow charger fixo_runtime_state_file (file (create getattr setattr open read write append unlink)))
(allow shell fixo_runtime_state_file (dir (getattr search open read write add_name remove_name)))
(allow shell fixo_runtime_state_file (file (create getattr setattr open read write append unlink)))
''';write(p,s)
p=T/'system_ext_a/system_ext_a/etc/selinux/system_ext_file_contexts';s=p.read_text();s+='\n/dev/fixo-charger(/.*)? u:object_r:fixo_runtime_state_file:s0\n/data/misc/fixo(/.*)? u:object_r:fixo_runtime_state_file:s0\n';write(p,s)
p=T/'system_a/system_a/system/etc/init/fixo-v9-state.rc';write(p,'''on post-fs-data
    mkdir /data/misc/fixo 0700 root root
    restorecon_recursive /data/misc/fixo
''')
print('Private runtime-state policy staged; merged-policy and device boot checks still required.')
