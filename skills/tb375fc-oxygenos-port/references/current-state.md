# Current state — 2026-09-14

## 2026-12-08 battery-saver click offline candidate

Owner flashing: no device operations performed. Built fixo_battery_saver_click v0.1-test, preserving OEM first prompt/consent, auto-dark preference and recovery. Both enable paths now check PowerManager success before theme/selection; rejection refreshes actual mode. Exact offline v10 source hash verified. Single-class change, onlyclasses2.dex;2775-class semantic comparison and APK/DEX checks pass. NOT installed/tested/staged into v10. Report reports/battery-saver-click-order-2026-12-08.md. Communication repair series remains obsolete.

## 2026-12-08 communication repair series obsolete / not needed

Owner cancelled contacts and all communication-sharing repair follow-ups. Prior iPhone/PBAP refresh/deleted-cache, HFP and SMS-contact candidates are historical only; do not automatically test, install, solidify or package them. No device/module/data or ROM-tree change was made for this status update. Preserve evidence; use the newer v10 stock-iPhone revert report as offline baseline. Non-communication rotation/wake/Settings/charger work is unaffected. Resume communication repair only on a new explicit owner request.

## 2026-12-07 postboot Settings/PBAP modules

Settings v9.2-test and dedicated PBAP v0.2-test installed and rebooted: exact mounted hashes verified, Settings/Bluetooth/SystemUI stable. Owner confirmed397 imported iPhone contacts; reboot imported397 again without visible duplication. PBAP v0.2 retains deleted cache rows; v0.3 cleanup candidate untested. Settings first raw-Dex test failed, rolled back and blocked; reassembled classes5 successor opens normally, hidden switch physical test pending. Charger test not installed. Active iPhone call observed, so further Bluetooth/reboot tests deferred. No v9 image changes and no HFP/Dolby experiments resumed. See reports/v9-runtime-repair-2026-12-07.md.

## 2026-12-07 v9 native startup trial

Owner confirmed temporary speaker rotation/lift wake repair. Module fixo_v9_native_runtime_trial v0.2-test now supplies exact shell zygote_exec entrypoint permission plus root-owned wake logging and owned-child supervision. Both native services are running after reboot; current helper payloads remain byte-identical to v9. Native physical regression pending. Settings lift linkage was lost in signed donor replacement; bounded DEX candidate built but not installed. Performance UI reached MTK FIXED_PERFORMANCE:1. Charger off-mode blanking and first-click power-saving UI remain open. No v9 package changes; HFP/Dolby paused. See reports/v9-runtime-repair-2026-12-07.md.

## Device and ROM

- Lenovo Xiaoxin Pad Pro 2025, hardware code `TB375FC`, MediaTek MT6897/Dimensity 8300 family.
- The ported OxygenOS 16 identifies itself as `OPD2203`; Android 16/API 36.
- Current fingerprint: `OnePlus/OPD2203/TB375FC:16/BP2A.250605.015/T.R4T3.4f08503-2ad84ab:user/release-keys`.
- The owner clean-flashed the port on 2026-09-14 before the confirmed module set was reinstalled.
- Root is available through Magisk. ADB executable: `C:\Program Files (x86)\MiFlashPro\adb.exe`.
- The tablet clock is unreliable after a clean flash. Use host-side artifact dates and saved snapshots for chronology.
- The live animation tier is the OxygenOS baseline: `persist.sys.oplus.anim_level=2`. The third-party `TB375FC_ColosOS` module is not installed.

## Confirmed working behavior

- On 2026-09-15 the owner confirmed that `fixo_fullscreen_caption` v0.5, `fixo_opd2514_ai_addons` v2.5, and `fixo_freeform_corner_gesture` v1.3 work together. Both the three-finger Mind Space gesture and bottom-corner fullscreen-to-freeform gesture work normally.

- Settings v3.9 opens normally and retains the previously confirmed OxygenOS UI, icons, About-device card, easter egg, and ColorOS-compatible RAM-expansion activity/writeback.
- International OnePlus account and Gallery components are active.
- OxygenOS software-update page/activity and required system permissions work.
- Smart-cover close/open sleep and wake works and follows the Settings switch.
- Display adaptive color and color-mode controls reach the MTK PQ engine. Color-mode changes have a long visible delay; the owner accepts this as a device characteristic.
- Fullscreen three-dot window controls and the bottom-corner fullscreen-to-freeform gesture work again after the clean-flash staged restore.
- SystemUI v0.5 retains the accepted drag-corner fallback and follow-finger back gesture animation.
- OPlus transition radius v1.1-test is confirmed at `26,26,26,26`. It removes the asymmetric oversized-radius flash during A/B gesture-bar quick switching while retaining acceptable desktop-to-fullscreen and fullscreen-to-freeform corner transitions.
- WeChat scanner and ZUI Camera startup policy failures remain fixed by the camera-policy v1.1 module.
- ZUI Camera legal/privacy links work through the Lenovo privacy package.
- ZUI Camera zoom capture no longer enters the incompatible Morpho HDSR path. Camera-safe v2.0 fixes the runtime support/status mix-up and keeps the built-in SR-disable switch effective.
- Four-speaker channels rotate with the display through the v2.1 bridge.
- Screen attention glue v0.2 is confirmed. It retries the ASI binding after boot, samples only near the display timeout, treats simultaneous face and gaze detection as presence, and refreshes `PowerManager.userActivity()` without injecting an input event. With a 15-second timeout it repeatedly extended the display timer, and the owner confirmed the feature works in normal use.
- Lift-to-wake v0.2 is active and follows the original OxygenOS Lift to wake switch while using the more sensitive ZUI MTK sensor type 23 path.
- Smart refresh v0.3 exposes the stock `智能切换` option and selects native secure mode 0. An active gesture sampled `120 Hz`; five seconds idle sampled `60 Hz`.

## Confirmed active modules

The 2026-09-14 clean-flash restore contains exactly these 12 active modules and no disable markers:

- `fixo_attention_asi` 0.1 in the clean-flash snapshot; it is now upgraded in place to confirmed v0.2-trial under the same module ID.
- `fixo_camera_optimize_disable` 1.1.
- `fixo_display_pq` 1.0.
- `fixo_freeform_corner_gesture` 1.2.
- `fixo_fullscreen_caption` 0.5.
- `fixo_global_apps` 1.0.
- `fixo_ota_system` 1.0.
- `fixo_settings_confirmed` 3.9. This is the sole Settings payload owner and supersedes v3.6.
- `fixo_speaker_rotation_prop` 2.1.
- `fixo_wake_gesture_glue` 0.2.
- `fixo_zui_lenovo_privacy` 1.2.
- `xiaoxin_hall_cover` 2.0.

Subsequent additions after the 12-module clean-flash snapshot:

- `fixo_launcher_corner_radius` 1.1-test. It upgrades the disabled v1.0 module in place and changes only `ro.oplus.display.rc.size` from the ROM's `65,65,65,65` to confirmed `26,26,26,26`.
- `fixo_smart_refresh` 0.3. The owner confirmed it usable with the Settings limitation documented below.
- `fixo_zui_camera_sr_disable` 2.0. It supersedes the property-only v1.0 module under the same ID and fixes the camera's runtime algorithm-support refresh.

The pre-AI clean-flash-derived baseline totaled 15 active module IDs. The owner-confirmed 2026-09-15 successor upgrades freeform to v1.3 and adds AI Providers v2.5 alongside SystemUI v0.5.

## Runtime verification

- `sys.boot_completed=1`.
- SystemUI PID remained `7008` across the required stability checks.
- `fixo_fullscreen_caption/runtime.log` reports `caption-overlay=ok pid=7008`.
- Mounted SystemUI SHA-256: `92c57e647c9520cb043be1d0a0cf010c6f1e7dec2b72129837b45cc261e57560`.
- Mounted Settings SHA-256: `dd16f3af8b453a9f8ebe19ee9fcf22be80682a8f8aac528c81c379707e63e2c0`.
- `persist.oplus.panorama.branch.enable=true`, `panoramic_forced_disable_state=0`, and the live feature table contains `oplus.software.wms.panorama_work_station`.
- `ro.oplus.display.rc.size=26,26,26,26`; SystemUI PID `7562` and Launcher PID `2529` remained stable across the post-boot checks.
- `fixo_attention_asi/runtime.log` reports `bind result=true` for the Google ASI attention component. Confirmed samples recorded `face=11`, `gaze=11`, `dispatch=true`, followed by successful display-timer extensions.
- Snapshot: `out/confirmed-selected-modules-2026-09-14/LIVE_DEVICE_STATE.txt`.
- Smart-refresh feature XML SHA-256: `e6f666f5d9fb31f3029d89ba259cdb9197d3df273ffc702c7ff0f3352431d0e7`; `oplus_customize_screen_refresh_rate=0`.
- ZUI Camera v2.0 mounted APK SHA-256: `42e55eb755521791ac757e6c8ca1d0b1c6b6fcdf02e7a29004a126fcface1676`; `debug.camera.morpho.sr.on=0`.
- ZUI Camera remained on one PID after launch and no new `SIGILL`/`libmorpho_HDSR.so` crash appeared. The owner then confirmed the repair.
- Full module audit: `reports/module-audit-2026-09-14.md`.

## Do not silently restore

- Preserve the exact confirmed AI/freeform trio: SystemUI v0.5 + AI Providers v2.5 + Freeform v1.3. Do not mix in `fixo_ai_a30_restore` or another AI/freeform version.

- AI Providers v2.5 is confirmed only with Freeform v1.3 and SystemUI v0.5. Other OPD2514/A.30 AI add-on experiments are not part of this milestone.
- `fixo_freeform_smooth_corner`, panorama v1.4, and third-party `speaker_rotation_fix` remain rejected experiments.
- Do not install several modules that mount the same Settings or SystemUI APK.

## Open or accepted issues

- Dolby UI and parameter writes work, but the audio stream still bypasses the restored DAP primary mix; the old Dolby trials are not confirmed fixes.
- OnePlus AI remains incomplete and is intentionally outside the confirmed milestone.
- “Material contour glow” can be exposed in Settings but has no confirmed Launcher/SystemUI render effect.
- GPS is not recorded as confirmed repaired.
- ZUI remains the hardware-compatible camera; model-specific zoom behavior requires a fresh focused log before further changes.
- Smart mode is not an all-app touch boost. `com.android.settings` is explicitly present in the stock OPlus TouchIdle blacklist, so continuous Settings scrolling remains at `60 Hz`; app-switch animation reaches `120 Hz` and returns to `60 Hz` when idle. The owner accepts this for v0.3. A broader fix would require an isolated `oplus_vrr_config.json` override and video/game/thermal regression testing.
- Screen attention v0.2 has two accepted limitations. Because sampling starts about six seconds before timeout, the panel can begin dimming before a positive result refreshes the timer, producing an occasional brief dim-then-bright transition. The landscape ASI model reports gaze detection but incorrectly reports zero frames "on screen", so the glue deliberately accepts face plus gaze; a nearby person can therefore occasionally be treated as looking at the display. The helper calls `PowerManager.userActivity()` and does not inject a key or touch event into applications.

## Immediate continuation rule

Preserve the 12-module 2026-09-14 base plus launcher-corner v1.1-test, smart-refresh v0.3, and camera-safe v2.0 before any new experiment. Check both presence and the Magisk `disable` marker. Install large Settings/global-app payloads first, reboot and let package scanning settle, then install SystemUI v0.5 alone; this avoids its 30-second stability guard observing unrelated first-boot restarts.


## 2026-12-06 full-screen volume background trial
Owner confirmed expanded volume background corners visually correct after installing io.github.mossback360.volumecorner v0.1-test and restarting SystemUI. Background-only hook reads current ro.oplus.display.rc.size=26,26,26,26; SystemUI APK unchanged. Independent hook-hit log and full reboot regression still pending; no ROM-tree staging. Source patch/volume-fullscreen-corner; archive temp4/volume-fullscreen-corner-v0.1. See reports/volume-fullscreen-corner-2026-12-06.md. Dolby work paused by owner; its v0.1 trial remains installed, GEQ restored, audible processing unconfirmed. HFP bridge unchanged.


## 2026-12-06 ROW account and weather configuration
Installed fixo_region_row_trial v0.2-test; reboot verified ROW identity and early-mounted feature XML hash 10fcc5764fabcf87adf92bae55fa524e4e3e09767efdd1ef907d775df49e87ad. Removed India Settings in_version flag, restored stock GLO EU membership/timezone endpoints, removed India-only weather host override; all unrelated feature entries unchanged. Owner replied everything now normal. No APK replacement, no locale/persist-region change or data wipe; actual account sign-in and isolated weather fallback A/B not independently tested. Archive temp4/international-region-account-v0.2; source patch/region-row-trial/build_v0_2.py. Native ROM-tree merge remains pending. See reports/international-account-weather-region-2026-12-06.md.

## 2026-12-06 confirmed first off-mode charger blank repair

Owner accepted charger v0.8: bypass only first secondary-display cleanup/redraw at0x1a024 (TBZ -> B0x1a084). Charger SHA256 c09e85b757f2fda950caa2101020bce24fa8f922b3a40b90811fd0d11efadb2a; paired with no-percent frontend v0.2. This is original OOS charger binary plus bounded patch, not an AOSP-recompiled frontend. Exact ZIPs archived in temp3/稳定安装/01-当前启用-Magisk; source and rollback under adjacent source/old-version folders. ROM solidification pending; no ROM tree changed. See reports/charger-first-secondary-redraw-2026-12-06.md for evidence and artifact hashes.
