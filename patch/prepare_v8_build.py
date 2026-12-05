"""Create a separate v8 build folder from v7 without altering v7 artifacts."""

from pathlib import Path
import shutil
import subprocess

base = Path('/tmp/fixo-rom-source')
old = base / 'v7-build'
new = base / 'v8-build'
assert old.is_dir() and not new.exists()
new.mkdir()
shutil.copytree(old / 'filesystems', new / 'filesystems')
(new / 'tools').symlink_to(old / 'tools', target_is_directory=True)
(new / 'rebuilt').mkdir()
(new / 'package').mkdir()
subprocess.run(['cp', '-al', str(old / 'package/image'), str(new / 'package/image')], check=True)
super_image = new / 'package/image/super.img'
assert super_image.stat().st_size == 9663676416
super_image.unlink()  # Only unlink the new directory entry, not v7's shared inode.
(new / 'package/image/super.img.sha256').unlink()

for name in ('build_images.sh', 'assemble_super.sh'):
    body = (old / name).read_text(encoding='utf-8')
    body = body.replace('/tmp/fixo-v7-repair-20261204', '/tmp/fixo-v8-repair-20261205')
    body = body.replace('super-v7', 'super-v8')
    target = new / name
    target.write_text(body, encoding='utf-8', newline='\n')
    target.chmod(0o755)

cfg = new / 'filesystems/product_a/config/product_a_fs_config'
with cfg.open('a', encoding='utf-8', newline='\n') as out:
    out.write('product_a/overlay/FixOAboutCardOverlay.apk 0 0 0644\n')
contexts = new / 'filesystems/product_a/config/product_a_file_contexts'
with contexts.open('a', encoding='utf-8', newline='\n') as out:
    out.write('/product_a/overlay/FixOAboutCardOverlay\\.apk u:object_r:system_file:s0\n')
print(new)
