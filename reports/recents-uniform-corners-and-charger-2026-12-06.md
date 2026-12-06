# Uniform Recents corners and charger restoration — 2026-12-06

## Recents corners: owner confirmed v0.7

Preserved artifact: out/launcher-recents-uniform-corner-v0.7-2026-12-06/launcher-recents-uniform-corner-v0.7-test.apk. SHA256 b162767d1842c2fee2e936aedbe56352d7326942516c3332ee266d087a63a2d9.

Launcher-only libxposed 102 module io.github.mossback360.quickcornertrace, scope com.android.launcher/0. Original Launcher APK remains unchanged, SHA256 5ee1555fd478024ae33c91057606eb6462dc26007c1c770bdcb409ae937f2eb9.

OplusTaskThumbnailViewImpl.calculateCornerRadius reselects the task radius in grid mode, bypassing earlier FullscreenDrawParams-only experiments. v0.6 changes the final normal/split fields and per-corner arrays. It derives 26px from ro.oplus.display.rc.size and compensates ancestor View scales plus the thumbnail canvas scale. Owner accepted steady cards, then reported a live app shrink grew corners before swapping to the small thumbnail.

v0.7 also overrides TaskViewSimulator.getCurrentCornerRadius ONLY during the synchronous three-argument onBuildTargetParams callback. Matrix scale converts the 26px display target to buffer coordinates. Keeps original crop/matrix/alpha/weight and animation timings. Deoptimizes the caller so its getter is not retained inline. Runtime hit: original 67.320694, matrix scale0.5941709, replacement43.758453 -> displayed26px. Owner said perfect after both branches were active.

Earlier v0.2 scale compensation, v0.4 callback-reset guard, v0.5 Home scale interpolation were rejected. Their source and raw logs remain in C:/Users/GY/Documents/GitHub/temp/charger-check-and-home-quickswitch-20261206. Do not package them as stable fixes.

IMPORTANT: this test build still defaults its debug.fixo.recents.uniformcorner property to0. It is NOT a persistent finished firmware solution. Set to1 for use; it resets on reboot. A persistent successor must change the default or use ROM configuration and be separately verified. Set property0 and redraw previews to restore stock; uninstall module and restart Launcher for full removal. Original confirmed-v0.6 backup exists on C. E archive includes current source/build/raw log/history. No ROM tree or partition image changed.

## Charger restoration

After owner saw the old ring, normal boot inventory confirmed both charger trial modules absent and old22-frame sprite hash2770f6deb50331635cab205ffe458b5093fca564a6aeea0c186c6dbb1fd14b81. Magisk currently30.7; no core upgrade done here.

Installed preserved fixo_charger_frontend_trial v0.1 (six-frame saved GLO art) and fixo_charger_verbose_trial v0.7 (patched charger/helper with18sec blank fallback). Rebooted normally. sys.boot_completed=1, neither module has disable marker. Live product battery sprite hash7c95e165f9696d9aa61cf5abcb5cbbafd6a00e3ebb50ac20e1fbc533834a8cfe, animation3cycles/6frames/750ms. This verifies NORMAL boot mounts only. Off-mode resource mounts, first blank, Power wake and updated percentage still require physical test. Do not claim charger repaired.

Restored debug.fixo.recents.uniformcorner=1 after this reboot. New charger trial packages are in original out/charger-frontend-aosp-v0.1-2026-12-05 and out/charger-drm-force-v0.7-2026-12-05. Disable either exact Magisk module to revert it; solidified ROM watcher remains unchanged.
## Charger no-percentage v0.2 prepared, not installed

Owner's off-mode test: first blank still has a brief battery/percentage frame. Owner requested removing numerical battery percentage if necessary. This does not establish the DRM blank issue as repaired or isolate percentage rendering as its cause.

Prepared fixo_charger_frontend_trial successor v0.2-no-percent-test, SHA25698d7f891d4b1ad70594e9f39ec2ea47c5ac279bd1c1f1679fdb4a6d200a461af. Source patch/charger-frontend-aosp-trial/build_v0_2.py, archive out/charger-frontend-no-percent-v0.2-2026-12-06/fixo-charger-frontend-no-percent-v0.2-test.zip. Sole payload change versus v0.1 is omitting percent_display. Six-frame PNG exact bytes, frame durations, cycles and fail image unchanged; no charger executable, power-key or blanking edits. ZIP paths/assertions passed. AOSP draw_percent skips an unset font; deployed vendor behavior still needs physical verification. References: https://android.googlesource.com/platform/system/core/+/8678872a0076d31335d91622b9b2b5d7b0fc3551/healthd/healthd_mode_charger.cpp and main InitAnimation/set_resource_root preserve empty optional percent font. No numerical labels were baked into the replacement sprite by this patch.

ADB HA2FNXNQ unavailable during preparation (owner testing charger). NOT installed yet. Wait for normal boot, then upgrade same module ID; verify live animation config contains no percent_display after reboot. Keep v0.1 ZIP and v0.7 DRM watcher untouched as rollback. User acceptance pending.
## v0.2 installed and normal-boot mount verified

Owner explicitly requested installation. Upgraded fixo_charger_frontend_trial using charger-frontend-no-percent-v0.2 ZIP and rebooted. sys.boot_completed=1, SystemUI PID2335 and Launcher PID2768. No disable marker on frontend or DRM watcher. Live /product/etc/res/values/charger/animation.txt has no percent_display directive and retains3cycles,6frames,750ms. Sprite SHA256 remains7c95e165f9696d9aa61cf5abcb5cbbafd6a00e3ebb50ac20e1fbc533834a8cfe; /system/bin/charger remainsca444a23efa4e760d23506df4e09c5249df05a9c265e9928f6844338cfae12b5. Restored uniform Recents debug property1 after reboot. No other module changes. Physical off-mode no-percentage display, first blank and Power wake NOT yet verified. Next ask owner to power off and test; do not state first-blank bug is solved.