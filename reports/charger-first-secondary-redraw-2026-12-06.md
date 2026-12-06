# First-only charger frame: secondary-display cleanup candidate — 2026-12-06

## Deployment correction

The current UI was NOT rebuilt from AOSP charger source. It is the original OOS charger with one klog-level instruction change, optional display watcher/helper, and replacement six-frame GLO image/config. No-percentage frontend v0.2 only omitted percent_display. Owner confirms numerical text disappeared, but an empty battery outline still flashes just before FIRST blank; later Power wake/blank cycles do not show it.

## Static evidence

AOSP healthd/healthd_mode_charger.cpp UpdateScreenState at cycle completion first resets animation (including cur_frame=0), blanks main screen, then if has_multiple_connectors calls BlankSecScreen. BlankSecScreen checks !init_screen_, wakes the opposite DRM index, redraws current animation, blanks it, then sets init_screen_=true. Thus it is first-only and redraws frame0 after reset. Source https://android.googlesource.com/platform/system/core/+/refs/heads/main/healthd/healthd_mode_charger.cpp . This is reference code, not recovered exact proprietary source.

The same control flow IS present in saved deployed OOS binary (base logging patch SHA256 ca444a23efa4e760d23506df4e09c5249df05a9c265e9928f6844338cfae12b5):
- 0x19fec/0x19ff0 reset cycle/frame; 0x1a010 first blank-screen indirect call.
- 0x1a020 tests backend multiple-connector predicate; 0x1a024 tbz w0,#0,0x1a084.
- 0x1a028 reads byte this+0xa; 0x1a02c skips cleanup when already initialized.
- 0x1a038 reads drm index; cmp/cset flips index; 0x1a050 blank(false,other).
- 0x1a060 calls redraw_screen at0x1c850 with reset animation and fail surface.
- 0x1a07c blank(true,other); 0x1a080 writes initialized byte1.
- 0x1a098 logs animation done, after the branch.

Historical report offmode-charger-event-trial-2026-11-14.md already records FIRST completion redrawing frame0 and82% before animation done; later completion did not repeat that redraw. That is independently consistent with this branch, but runtime branch entry and actual opposite-index mapping to physical panel have not been captured in the current build.

## Minimal trial PREPARED, NOT INSTALLED

Patch exactly one instruction at VA/file offset0x1a024: bytes00 03 00 36 (TBZ result) ->18 00 00 14 (unconditional B0x1a084). This bypasses ONLY extra secondary-display cleanup; initial main blank, ordinary redraw, animation timing, Power handling and v0.7 watcher/helper stay byte-identical. Keep multiple-connector query itself. Intended device is single physical panel; do not generalize to dual-panel devices. Does not prove driver/DRM first-blank issue resolved.

Source patch/charger_drm_force/build_skip_secondary_blank_v0_8.py validates ELF64LE/AArch64, exact base SHA, load-segment VA->file mapping, original branch and initialized guard, and that bytes outside the one instruction are unchanged. Preserves original v0.7 ZIP entry set; only charger and module.prop differ. Same module ID fixo_charger_verbose_trial, versionCode8. Retains separate no-percent frontend v0.2.

Artifact out/charger-skip-secondary-first-blank-v0.8-2026-12-06/fixo-charger-skip-secondary-first-blank-v0.8-test.zip SHA256 a196df1775ed2c160596cded330e8f2fc0999aa19a65f03e043129d376240134. Patched charger SHA256 c09e85b757f2fda950caa2101020bce24fa8f922b3a40b90811fd0d11efadb2a. llvm-objdump confirms B0x1a084. No device operation performed; ADB absent during analysis.

Next: owner normal boot; install same-IDv0.8, reboot and verify mounted charger hash. Physical test: first blank must not flash empty frame; repeated Power wake/blank remain correct. If successful, runtime A/B supports this branch as the artifact source, but does not prove which backend/driver mapping caused it. Roll back exact v0.7 ZIP if blank/wake regresses. Do not add to stable/ROM tree until accepted.
## v0.8 installed; normal boot verified

Owner explicitly authorized flashing the prepared trial. Preflight live charger matched v0.7 ca444a23..., frontend v0.2. Installed v0.8 same Magisk module ID and rebooted. sys.boot_completed=1, SystemUI PID2341, Launcher PID2689. Mounted charger SHA256 c09e85b757f2fda950caa2101020bce24fa8f922b3a40b90811fd0d11efadb2a, module versionCode8, no disable marker. No-percentage6-frame product animation remains mounted. Restored debug.fixo.recents.uniformcorner=1 after reboot. Actual off-mode first blank / repeated Power wake test pending. No stable or ROM-tree replacement yet.
## Owner accepted v0.8 — 2026-12-06

Owner reported "非常成功" after the requested off-mode comparison. Mark the first-only empty-battery redraw fix as physically confirmed. It supports the first-only secondary-display cleanup block as the source of the visible flash; exact connector/DRM mapping still not established. Do not infer a new all-scenarios charging/battery HAL validation.

Confirmed installed combination: charger skip-secondary v0.8 + no-percentage frontend v0.2, with existing v0.7 watcher logic preserved in v0.8. Both exact ZIPs copied into temp3/稳定安装/01-当前启用-Magisk. Source archived in 03-ROM固化源码-勿刷入/charger-confirmed-v0.8; original v0.7 and frontend v0.1 ZIPs in 04-旧版本-勿刷入/charger-before-v0.8. Preserve these originals.

Solidification is still pending. No partition, ROM tree or init_boot modified during this repair. Integrate the exact patched charger, helper and no-percent resource config later; translate module post-fs watcher to validated native-init paths/domain rather than blindly copying a Magisk-context script. Recheck service timing, SELinux and first blank after ROM integration.