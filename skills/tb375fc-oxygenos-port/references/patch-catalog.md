# Patch catalog

## 2026-12-08 battery-saver click order v0.1 offline trial

Module fixo_battery_saver_click ZIP df7011a79754d584d6bf5eeaf1fb499a75112a797ab4135db618a540546c23ed. Exact v10-matching Battery source a4060e58a1564cb80e204c1e8a1715ef8a4ac3687b26bee1eb3795a642214e9d. Preserve original prompt/dark preference; success-gate theme and local selection in both enable paths. Only classes2.dex and one class logic differ. Offline checks pass; not installed, not device-tested, not ROM-staged. Source patch/battery-saver-click-order, report reports/battery-saver-click-order-2026-12-08.md, artifact temp4/battery-saving-2026-12-08. Disable module/reboot for future rollback; current flashing tablet untouched.

## 2026-12-08 iPhone/communication candidates obsolete by owner request

All previous contacts/PBAP import, dedup and deleted-cache candidates (including fixo_v9_pbap_client v0.1/v0.2 and pending v0.3), HFP and SMS-contact/shared-communication repair follow-ups are no longer needed. Keep archives/source/historical test results, but do not treat them as current recommendations or resume testing, installation, solidification or packaging. This documentation update did not disable/uninstall modules, clear data or modify ROM trees. Non-communication modules in the mixed v9 report remain separately scoped. New explicit owner request required to reconsider communication work.

## 2026-12-07 Settings and PBAP postboot successors

fixo_settings_confirmed v9.2-test ZIP8f2858d7856d7af4ae6fb431d0330600da323e52613813963546e010776d95de, mounted APK94a8f295d98f5c6f77c13f9e4a58baf0a349d6188b40abefcb1882b7dae4ed99. fixo_v9_pbap_client v0.2-test ZIP92ade8b87a21ce1968d731331358dbf71ac84178e633898b5c677d145d3f1de2, mounted APKb71e61628978dadde9446adc141c96c6fad775fb406d3048b8920e35aedf77c1. Both reboot tested. Owner confirmed397 contacts; postboot397 again. PBAP visible dedup works in this test, deleted-cache-row cleanup v0.3 remains untested. Settings raw-Dex candidate abandoned (unsorted string IDs); use reassembled classes5 successor only. Source patch/v9-runtime-repair, full report reports/v9-runtime-repair-2026-12-07.md. Charger policy-only test remains uninstalled. Disable corresponding module and reboot for rollback.

## 2026-12-07 v9 runtime trial v0.2

Module fixo_v9_native_runtime_trial v0.2-test ZIP SHA256 adb305a63baf0528e874f7edb035b940e29d8bac52796ae6c2753822d14b77bb. Tested exact live permission `allow shell zygote_exec file entrypoint`; native speaker and wake services running after reboot. Wake log relocated to /data/misc/fixo; supervisor tracks its own child. Owner confirmed physical behavior with preceding temporary Magisk-context launch; post-reboot native physical check pending. v0.1 RC replacement attempt superseded due init parse timing. Archive/source in temp4/v9-runtime-test-2026-12-07, report reports/v9-runtime-repair-2026-12-07.md. Disable module and reboot to restore v9; images untouched.

Generated ZIP/APK artifacts under `out/` are local and intentionally ignored by Git. Source scripts and module trees under `patch/`, `hall/`, and `hall-v2/` are the durable record. Verify checksums before installation.

## Current confirmed set — 2026-09-14

| Module ID | Version | Purpose | Current artifact | ZIP SHA-256 |
|---|---:|---|---|---|
| `fixo_settings_confirmed` | 3.9 | OxygenOS Settings UI plus working RAM expansion | `out/memory-expand-coloros-activity-v39-2026-09-12/fixo-settings-memory-expand-coloros-activity-v3.9-magisk.zip` | `df527eb814bb107ee57aaba57eb74bf61c52ca15c82dc00dfbe53b826ede30ac` |
| `fixo_fullscreen_caption` | 0.5 | Three-dot controls, drag-radius fallback, follow-finger back gesture | `out/systemui-gesture-polish-v0.5-2026-09-11/fixo-systemui-gesture-polish-v0.5-magisk.zip` | `dae75d0b2d274c1224714316434e4bb60cbc49f6e74d1e73ef45f07b931cf3e2` |
| `fixo_camera_optimize_disable` | 1.1 | Disable the Oplus scanner/camera startup policy | `out/camera-optimize-disable-2026-09-10/fixo-camera-optimize-disable-v1.1-magisk.zip` | `f97613c5a9ef5305f19ac2dd4ac743525d3043cbd9b874ca2e12a6f4003529f9` |
| `fixo_zui_camera_sr_disable` | 2.0 | Keep Morpho SR disabled across runtime parameter refresh and prevent zoom-capture SIGILL | `out/zui-camera-sr-runtime-fix-v2.0-2026-09-14/fixo-zui-camera-sr-disable-v2.0-magisk.zip` | `9a9a7ed67920f8991a1b397f870bc12eb0fdfd4f41cc736a8ac40b3749e1b5f2` |
| `fixo_launcher_corner_radius` | 1.1-test | Use the confirmed 26 px OPlus primary-display radius for desktop, freeform, and A/B quick-switch transitions | `out/launcher-corner-radius-v1.1-test-confirmed-2026-09-14/fixo-launcher-corner-radius-v1.1-test-magisk.zip` | `886a92ed8f87fd0b740dea49ea3bbba6ffa7745c35b4bb0363cfcd77150a6c1d` |
| `fixo_display_pq` | 1.0 | MTK PQ bridge for adaptive color and color modes | `out/display-pq-bridge-2026-09-08/fixo-display-pq-v1.0-magisk.zip` | `5d7d1f7c3dd64adafe7898d33f8bf3d2bdeca027ae6a450befb2e64005a8e286` |
| `fixo_freeform_corner_gesture` | 1.3 | Enable Panorama/bottom-corner freeform while sharing the combined feature XML with AI v2.5 | `../temp/freeform-corner-gesture-v1.3-2026-09-12/fixo-freeform-corner-gesture-v1.3-magisk.zip` | `7588a1901e87add29c1faa1d60198926082334397772cc54e4da066610978f2b` |
| `fixo_opd2514_ai_addons` | 2.5 | Add AIMemory/Mind Space, AIPaint and DMP; provide the combined Mind Space + Panorama feature XML with freeform v1.3 | `../temp/opd2514-ai-addons-v2.5-2026-09-12/fixo-opd2514-oneplus-ai-v2.5-magisk.zip` | `18bc794e4d23cbf528055b63bf9cb2d73857aa0a2b54a336d0163ac025521caf` |
| `fixo_global_apps` | 1.0 | International OnePlus Gallery/account components | `out/global-apps-overlay-2026-09-08/fixo-global-apps-v1.0-magisk.zip` | `106de26b224bbdb1b078c8bb332433528183f851d988cd61c5d5feefb09afa37` |
| `fixo_ota_system` | 1.0 | OxygenOS updater activity and permissions | `out/ota-system-restore-2026-09-07/fixo-ota-system-magisk.zip` | `dae68e01dd3815097f49e07879ba251757a062e4c47de797868be4706b3ef458` |
| `xiaoxin_hall_cover` | 2.0 | Settings-linked hall-cover sleep/wake | `out/hall-settings-linked-confirmed-2026-09-08/xiaoxin-hall-settings-linked-v2-magisk.zip` | `57b64c3d7e5b1864577762cdd54b5cc329c40e5609f8a8487df92d4775fed365` |
| `fixo_speaker_rotation_prop` | 2.1 | Rotate physical speaker channels with display | `out/speaker-rotation-confirmed-2026-09-11/fixo-speaker-rotation-bridge-v2.1-magisk.zip` | `9c40cb9575498511e3e8e4fd206232802f3bce6e36b2ee29005f5717ef0fd92e` |
| `fixo_zui_lenovo_privacy` | 1.2 | ZUI Camera agreement/privacy activities | `out/zui-camera-privacy-test-2026-09-08/fixo-zui-camera-privacy-v1.2-magisk.zip` | `836f2406258c6fd8a6796b48b237ea5f720ae94762979b9ed47decf2a5c05998` |
| `fixo_attention_asi` | 0.2-trial | Retry Google ASI binding and extend the display timer from face-plus-gaze presence without input injection | `out/attention-asi-glue-v0.2-2026-09-14/fixo-attention-asi-v0.2-trial-magisk.zip` | `c05e9acc429e691d737eae054354dbb8ee7a9fb20fd54f4b0605946d2187613e` |
| `fixo_wake_gesture_glue` | 0.2 | ZUI-sensitive MTK sensor-23 lift-to-wake bridge | `out/wake-gesture-glue-v02-2026-09-12/fixo-wake-gesture-glue-v0.2-magisk.zip` | `0accefa7b0d9022d790f8c73a2f1cd38653bd1ef87112f9fbcc3024e0fabdc16` |
| `fixo_smart_refresh` | 0.3 | Expose native OPlus `智能切换` and mode 0 | `out/smart-refresh-feature-v0.3-2026-09-14/fixo-smart-refresh-v0.3-magisk.zip` | `a67f428c8e246f50461d387757aa571a56fa02ae31fe5330643922fc4f2d709e` |

Current mounted APK hashes:

- SystemUI v0.5: `92c57e647c9520cb043be1d0a0cf010c6f1e7dec2b72129837b45cc261e57560`.
- Settings v3.9: `dd16f3af8b453a9f8ebe19ee9fcf22be80682a8f8aac528c81c379707e63e2c0`.
- Smart-refresh mounted feature XML: `e6f666f5d9fb31f3029d89ba259cdb9197d3df273ffc702c7ff0f3352431d0e7`.
- ZUI Camera v2.0: `42e55eb755521791ac757e6c8ca1d0b1c6b6fcdf02e7a29004a126fcface1676`.

Smart-refresh v0.3 is confirmed usable, with a deliberate recorded limit: Settings scrolling stays at `60 Hz` because the stock TouchIdle configuration blacklists `com.android.settings`. The observed native behavior is `120 Hz` during an active gesture and `60 Hz` after five seconds idle. Treat an `oplus_vrr_config.json` override as a new experiment, not part of v0.3.

Camera-safe v2.0 changes only `classes.dex` in the exact installed ZUI Camera base (`6752402e1d1f2308941d50aaf056f9a69246337884f7cc1b9a7905b9f5f2c9ba`). It changes the first call in `AlgoController.updateAlgoParams()` from `getMultiFrameStatus()` to `getMultiFrameSupport()`, retaining the built-in SR-disable property and avoiding the incompatible `libmorpho_HDSR.so` path.

Screen-attention v0.2 fixes the v0.1 boot race by retrying until `cmd attention setTestableAttentionService com.google.android.as` returns `true`. Near timeout, ASI normally completes 11 frames in under one second. The tablet's landscape orientation makes ASI report valid face and gaze frames but zero "gaze on screen" frames, so v0.2 deliberately uses face plus gaze as the presence signal and calls `PowerManager.userActivity()` through a 1.4 KB helper APK (SHA-256 `755a62d642204de06737a28325825634b25f4eb66f55f83b418d5bd9f32217fa`). This creates no key/touch input. Accepted limitations are an occasional dim-then-bright transition near timeout and occasional false positives when a person is merely nearby.

Launcher-corner v1.1-test supersedes the disabled v1.0 module under the same ID. The ROM value `65,65,65,65` caused the asymmetric oversized-radius flash during gesture-bar A/B quick switching, while the earlier `0,0,0,0` experiment targeted desktop-to-fullscreen launch only. The owner confirmed `26,26,26,26` across the requested desktop-launch, A/B quick-switch, and fullscreen-to-freeform checks. It changes only the primary property; the secondary-display property is left untouched. The rejected standalone `fixo_freeform_smooth_corner` module remains absent.

## GitHub release comparison

The existing `modules-2026-09-09` release already has byte-identical PQ 1.0, global apps 1.0, OTA 1.0, and ZUI privacy 1.2 assets. They must not be uploaded again.

The release hall v2 archive differs only because the local archive also contains `README.md`; `module.prop` and `service.sh` are byte-identical, and the version remains 2.0. Per owner instruction, do not republish it without a version bump.

The `modules-2026-09-14` release contains only new or version-changed assets: Settings 3.9, SystemUI 0.5, camera policy 1.1, corner gesture 1.2, speaker rotation 2.1, attention 0.1, and wake gesture 0.2.

## Archived or rejected experiments

| Experiment | Location/source | Result |
|---|---|---|
| Panorama tablet gate v1.4 | `out/panorama-tablet-gate-v1.4-abandoned-2026-09-14/` | Registered deeper branch hooks but did not restore the gesture; rejected and superseded by confirmed v1.2. |
| Formal freeform radius interpolation v0.4 | `patch/archive/build_systemui_animation_v04.py` | Functioned, but owner rejected the look. |
| `fixo_freeform_smooth_corner` | `out/rounded-corner-transition-2026-09-11/` | Ineffective; keep disabled/not installed. |
| OPD2514/A.30 AI add-ons other than v2.5 | `patch/build_opd2514_ai.py`, local `out/opd2514-ai-addons-*` | Do not mix with the confirmed v2.5 + Freeform v1.3 + SystemUI v0.5 combination. The separate A.30 restore remains rejected. |
| Material contour glow | `patch/material-stroke/` | Settings switch appeared, render effect absent. |
| Dolby DAP trials | `patch/dolby-dap-overlay/` | UI/IPC restored but no audible DSP effect. |
| Third-party `speaker_rotation_fix` | local analyzed archive | Caused a second-screen boot hang. |

## Replacement-module invariant

`fixo_fullscreen_caption` is the only active SystemUI payload owner. `fixo_settings_confirmed` is the only active Settings payload owner. Extend those module IDs as upgrades; never activate competing bind mounts for either APK.


## 2026-12-06 full-screen volume background trial
Owner confirmed expanded volume background corners visually correct after installing io.github.mossback360.volumecorner v0.1-test and restarting SystemUI. Background-only hook reads current ro.oplus.display.rc.size=26,26,26,26; SystemUI APK unchanged. Independent hook-hit log and full reboot regression still pending; no ROM-tree staging. Source patch/volume-fullscreen-corner; archive temp4/volume-fullscreen-corner-v0.1. See reports/volume-fullscreen-corner-2026-12-06.md. Dolby work paused by owner; its v0.1 trial remains installed, GEQ restored, audible processing unconfirmed. HFP bridge unchanged.


## 2026-12-06 ROW account and weather configuration
Installed fixo_region_row_trial v0.2-test; reboot verified ROW identity and early-mounted feature XML hash 10fcc5764fabcf87adf92bae55fa524e4e3e09767efdd1ef907d775df49e87ad. Removed India Settings in_version flag, restored stock GLO EU membership/timezone endpoints, removed India-only weather host override; all unrelated feature entries unchanged. Owner replied everything now normal. No APK replacement, no locale/persist-region change or data wipe; actual account sign-in and isolated weather fallback A/B not independently tested. Archive temp4/international-region-account-v0.2; source patch/region-row-trial/build_v0_2.py. Native ROM-tree merge remains pending. See reports/international-account-weather-region-2026-12-06.md.

## 2026-12-06 confirmed first off-mode charger blank repair

Owner accepted charger v0.8: bypass only first secondary-display cleanup/redraw at0x1a024 (TBZ -> B0x1a084). Charger SHA256 c09e85b757f2fda950caa2101020bce24fa8f922b3a40b90811fd0d11efadb2a; paired with no-percent frontend v0.2. This is original OOS charger binary plus bounded patch, not an AOSP-recompiled frontend. Exact ZIPs archived in temp3/稳定安装/01-当前启用-Magisk; source and rollback under adjacent source/old-version folders. ROM solidification pending; no ROM tree changed. See reports/charger-first-secondary-redraw-2026-12-06.md for evidence and artifact hashes.
