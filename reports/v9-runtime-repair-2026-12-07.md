# v9 runtime repair, 2026-12-07

Authoritative repository: E:/工程/github/xiaoxin Oxygen/fixO.
v9 package and images remain unchanged. HFP and Dolby remain paused.

## Findings

- Speaker JAR is the confirmed v2.4, SHA256 97a873132db89c6ec6a3f784c2e3760a807b6bed23671be443b72ad962773004. Native init repeatedly exits 127: shell domain denied `entrypoint` on `zygote_exec` for app_process64. This is a startup-policy failure, not a missing payload.
- Lift DEX SHA256 f34e8ba607a5d8e7b3b9c2c4b4c7e936df6188d1f5feb5c22e2a8e9c7175d7f8. Global ambient_tilt_to_wake=1. The root/shell native service cannot create its log in shell-owned /data/local/tmp without DAC bypass. Redirection prevents the child from starting.
- Current Settings SHA256 f200f0552c67b25c1d1581eb10c2f0fe0173f4df51a8bd93095d690611a732cf. Its LiftToWakePreferenceController still reads/writes Secure.wake_gesture_enabled, while the backend uses Global.ambient_tilt_to_wake. The old Settings controller fix was lost in the donor replacement. UI linkage remains to repair.
- Current AutoRotatePreferenceController isChecked=!isRotationLocked and setChecked(on) sets lock(!on). Portrait Orientation Lock is misleading: it actually controls auto-rotation, and does not force portrait. Owner confirms this is the developer-enabled hidden Display page; preserve that entrance.
- Charger binary SHA256 c09e85b757f2fda950caa2101020bce24fa8f922b3a40b90811fd0d11efadb2a exactly matches confirmed v0.8. Native charger watcher runs in charger domain; pidfd_getfd/ptrace and kernel log permissions and foreground dmesg lifecycle require off-mode evidence. No charger patch installed or charger-mode test performed this session.
- Performance bridge is running, ro.build.release_type=true, nandswap.storage.min=19. Owner toggled performance; actual MTK Power HAL logged Mode::FIXED_PERFORMANCE:1 at device time 02:16:21.852. Later System high_performance_mode_on=0 and low_power=0 / Battery Saver OFF. Backend control path works; no benchmark claim. Owner reports first power-saving click changes dark theme without selecting mode; second click selects it. Root cause remains unverified.

## Tests and artifacts

Owner confirmed both speaker rotation and physical lift wake normal with temporary byte-identical helpers launched in Magisk context. Temporary launch stopped by subsequent reboot.

v0.1 native trial ZIP 407ffada8b7c28a42cdac094a6ecf5be0c2fbdc8e001e3389612f8b91d8347ca: superseded. RC magic mount is too late for init parse; speaker remained restarting. Wake helper did run in shell domain with the new log path. Keep archive as failed experiment, not stable.

v0.2 native trial ZIP adb305a63baf0528e874f7edb035b940e29d8bac52796ae6c2753822d14b77bb: same module ID fixo_v9_native_runtime_trial. Exact rule `allow shell zygote_exec file entrypoint`, wake script uses /data/misc/fixo and one owned child PID. No Settings/APK/JAR/charger replacement. ZIP entries and CRC asserted. Installed; live exact-rule test made both init services running and logged rotation=1 / gsensor_rotation=0. Second reboot verification pending at report creation.

Rollback: `su -c 'touch /data/adb/modules/fixo_v9_native_runtime_trial/disable'` then reboot. This restores original v9 payload and policy. No flash needed. v9 originals immutable.

## Remaining

Second reboot verification completed: sys.boot_completed=1, speaker init service running (app_process PID3959), wake init service running (shell-domain fixo_wake_glue PID4105), SystemUI PID2249 stable across checks. New bounded lift DEX candidate SHA256 bb33452bb4fe7de7bed8f12b47a76455b06892f11941f142fe1c9474114baa08; only two Settings API method indexes and the 20-byte key change plus DEX checksums, all asserted. Not installed. Physical behavior of the native module after reboot still needs owner check.

Verify v0.2 across reboot and owner physical regression; repair Settings lift linkage and misleading orientation title; capture charger-mode evidence and make separate reversible charger patch; reproduce first-click power-saving failure. Only after these repairs proceed to iPhone communication sharing as owner requested. Do not automatically restart old HFP experiments.
