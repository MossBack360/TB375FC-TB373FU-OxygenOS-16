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