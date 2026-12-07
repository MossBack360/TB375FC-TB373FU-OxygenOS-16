"""Build an isolated native-init trial; preserve the v9 image and helper bytes."""
from pathlib import Path
import hashlib
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
old_rc = (ROOT / 'baseline-speaker.rc').read_bytes()
assert b'service fixo_speaker_rotation /system/bin/app_process /system/bin com.fixo.rotation.RotationBridge' in old_rc
rc = old_rc.replace(
    b'/system/bin/app_process /system/bin com.fixo.rotation.RotationBridge',
    b'/system/bin/sh /system/etc/fixo/speaker-rotation-start.sh', 1)
launcher = b'''#!/system/bin/sh
export CLASSPATH=/system/etc/fixo/speaker-rotation.jar
exec /system/bin/app_process /system/bin com.fixo.rotation.RotationBridge
'''
wake = b'''#!/system/bin/sh
# One owned child; avoid pidof scanning unrelated root processes in shell domain.
LOG=/data/misc/fixo/wake-gesture.log
child=
trap 'test -n "$child" && kill "$child" 2>/dev/null' EXIT
until [ "$(getprop sys.boot_completed)" = 1 ]; do sleep 2; done
while true; do
    enabled=$(settings get global ambient_tilt_to_wake 2>/dev/null)
    if [ "$enabled" = 1 ]; then
        if [ -z "$child" ] || ! kill -0 "$child" 2>/dev/null; then
            printf '%s starting daemon\\n' "$(date '+%F %T')" >> "$LOG"
            CLASSPATH=/system/etc/fixo/wake-glue.dex app_process /system/bin --nice-name=fixo_wake_glue com.fixo.wake.WakeGestureDaemon >> "$LOG" 2>&1 &
            child=$!
        fi
    elif [ -n "$child" ]; then
        kill "$child" 2>/dev/null
        wait "$child" 2>/dev/null
        child=
    fi
    sleep 3
done
'''
entries = {
 'module.prop': b'id=fixo_v9_native_runtime_trial\nname=FixO v9 native startup test\nversion=0.2-test\nversionCode=2\nauthor=MossBack360\ndescription=Fix init speaker entrypoint and wake log DAC; original helper payloads unchanged.\n',
 'sepolicy.rule': b'allow shell zygote_exec file entrypoint\n',
 'system/etc/fixo/wake-gesture.sh': wake,
 'customize.sh': b'''#!/system/bin/sh
test "$(sha256sum /system/etc/fixo/speaker-rotation.jar | cut -d ' ' -f1)" = 97a873132db89c6ec6a3f784c2e3760a807b6bed23671be443b72ad962773004 || abort 'Speaker baseline mismatch'
test "$(sha256sum /system/etc/fixo/wake-glue.dex | cut -d ' ' -f1)" = f34e8ba607a5d8e7b3b9c2c4b4c7e936df6188d1f5feb5c22e2a8e9c7175d7f8 || abort 'Wake baseline mismatch'
set_perm_recursive "$MODPATH/system" 0 0 0755 0644
set_perm "$MODPATH/system/etc/fixo/wake-gesture.sh" 0 0 0755
''',
}
dest = ROOT / 'fixo-v9-native-runtime-v0.2-test.zip'
assert not dest.exists(), 'Preserve existing test archive'
with ZipFile(dest, 'w', ZIP_DEFLATED) as z:
    for name, data in entries.items():
        assert '\\' not in name
        z.writestr(name, data)
with ZipFile(dest) as z:
    assert z.testzip() is None
    assert set(z.namelist()) == set(entries)
print(dest)
print(hashlib.sha256(dest.read_bytes()).hexdigest())
