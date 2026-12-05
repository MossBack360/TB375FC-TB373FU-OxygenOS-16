# Settings, region, iPhone and charger trials — 2026-12-05

These are Magisk trials on the v7 tablet, not changes to the unflashed v8 `super.img`.

## About Device card

`AboutDeviceOtaUpdatePreference.showEasterEggVideo(false)` calls `getTopDrawableBg()` after the video ends. This chooses `device_ota_card_bg_16_land` in the OOS16 tablet layout and overwrites `about_device_top_video_last_frame_land`. The older overlay covered only the latter. `fixo_about_card_overlay_trial` v0.3 overlays both groups with the archived OxygenOS OTA red/blue art. After boot and animation completion, the stable card screenshot showed the intended red/blue background and `Lenovo Xiaoxin Pad Pro 12.7`. The original signed Settings APK remains intact.

## International region

`fixo_region_row_trial` v0.1 sets the four GLO reference `ro.*` region properties (`ROW_all`, `ROW`, `ROW`, `1EP0000`). After boot `persist.sys.oplus.region=GB`; the runtime `WizardRegionPicker` displayed the full country list, beginning with UK, Egypt and Algeria. `persist.sys.locale=zh-Hans-IN` has not been forced, to preserve the user's Chinese UI. A fresh setup wizard after flashing has not yet been tested. The preinstalled India OnePlus Store app remains a separate package.

## RAM optimization

The Settings `oplus_ram_expand_settings.xml` uses a non-clickable label and `RamCompressUsageFragment`. Its task reads per-process `Debug.MemoryInfo.getTotalSwappedOutPss()`, and `showMemoryStatus()` shows the “memory status good” fallback when no optimization history exists. This string does not measure the ZRAM backing device or prove that writeback failed. The current `/sys/block/zram0/bd_stat` was `0 0 0` after this boot; a prior forced test on the 4 GB backing file recorded `1 0 1`.

## iPhone link orientation

`OPSynergy` (`com.oplus.linker`) declares `IphoneLinkActivity` portrait and non-resizable. The platform exposes `OVERRIDE_ANY_ORIENTATION_TO_USER` (change 310816437). `am compat enable OVERRIDE_ANY_ORIENTATION_TO_USER com.oplus.linker` followed by a force-stop changed the activity to the tablet's landscape orientation; screenshot showed a full-width Communication Sharing page without crash. A Magisk service trial repeats the per-package override after boot. After reboot, `sys.boot_completed=1`, its `service.sh` was executable and `dumpsys platform_compat` still showed `packageOverrides={com.oplus.linker=true}`; a second direct launch remained landscape. To distinguish script behavior from a persistent compat setting, the override was explicitly disabled and the module `service.sh` manually run; it re-enabled the package override. This change affects the whole `com.oplus.linker` package, not only the iPhone page; a functional phone-to-tablet test remains unavailable.

## Off-mode charger frontend

`fixo_charger_frontend_trial` v0.1 swaps only `/product/etc/res/images/charger/battery_scale.png` and the matching `animation.txt` from 22 frames to 6 frames using the saved official GLO battery sprite and an AOSP-style frame sequence. The device rebooted with both paths mounted and the expected image SHA-256 `7c95e165...`. The executable, font, fail image, charging HAL and watcher were not changed. This only establishes installation; the first off-mode animation, blank screen and Power-key wake behavior require a physical powered-off test.

## AI and Settings

Runtime inventory: `com.oplus.battery`, `com.oplus.eyeprotect`, `com.oplus.smartengine`, `com.oplus.motionsense`, `com.oplus.networksense` and AI packages exist. `secure adaptive_sleep=1` and `system screen_brightness_mode=1`; the user previously confirmed attention and raise-to-wake behavior. `smart_charge_switch_state=0`; this does not prove smart charging is functioning. `SmartEyeProtectActivity` opened and rendered its reminder toggle without crashing, but no camera/eye-protection effect was measured. No controlled lighting, charging-routine, network or face-orientation test has been completed. The original signed Settings plus the framework one-method compatibility module previously passed 13/14 top-level fragment launches and normal About Device. This boot's additional intent smoke test launched Settings, Applications, Manage Applications, Display, Sound, Notifications, Accessibility, Storage, Battery Saver and Refresh Rate with a stable Settings PID and no `FATAL EXCEPTION` in the crash buffer; `am start -W` separately confirmed Refresh Rate `Status: ok`. This covers key regression paths, not every nested option.

## Packages

- `out/about-card-oos-v0.3-2026-12-05/fixo-about-card-oos-v0.3-test.zip`
- `out/region-row-trial-2026-12-05/fixo-region-row-v0.1-test.zip`
- `out/iphone-landscape-compat-v0.1-2026-12-05/fixo-iphone-landscape-compat-v0.1-test.zip`
- `out/charger-frontend-aosp-v0.1-2026-12-05/fixo-charger-frontend-aosp-v0.1-test.zip`
