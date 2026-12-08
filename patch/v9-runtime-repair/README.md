# v9 runtime test source

## Communication sources retired, 2026-12-08

Owner cancelled contacts and communication-sharing repairs. The PBAP property,
refresh and hard-delete scripts below are retained as historical source only;
do not run, install, solidify or package them as current fixes. The pending v0.3
candidate is not a next task. This does not retire the unrelated Settings,
rotation/wake or charger sources. No device/module/data change was made when
recording this status. See the newer v10 stock-iPhone revert report.

Work in a new isolated dated directory with copies of these source scripts.
Pull the exact v9 Settings.apk and Bluetooth.apk under the input names in the
scripts; never commit those proprietary inputs or generated APK/DEX/ZIP files.
Source hashes are asserted. The working experiment is
`temp4/v9-runtime-test-2026-12-07`, separate from the frozen v9 image/package.

## Current tested candidates

- `build_native_trial.py`: installed native-startup module v0.2. Needs the pulled
  original speaker RC as baseline-speaker.rc. Exact JAR/DEX source hashes are
  checked at module install.
- `rebuild_lift_dex.py` then `build_settings_trial.py`: Settings v9.2 postboot
  module. Copy repository patch/v9-solidification/DexEdit.java into the experiment
  and compile with `javac -cp <repo>/tools/apktool_3.0.3.jar DexEdit.java` first.
  APK source name Settings-v9.apk. Only the lift controller source changes;
  resource title uses bounded unstyled UTF-8 pool bytes. Android resource table
  and ZIP alignment were checked; live Settings launched successfully.
- `decode_bluetooth.py`, `patch_bluetooth_refresh.py`, then
  `build_pbap_refresh_trial.py`: PBAP-only v0.2 postboot module. Input name
  Bluetooth-v9.apk, same DexEdit dependency. Only addAccount success paths and
  the new account-scoped helper are changed. HFP/audio methods are untouched.
  Reboot test imported397 visible records again without794 visible duplicates.
- Settings/PBAP both retain original signer blocks as ROM metadata. They are
  not newly cryptographically signed APKs. Use only the bounded postboot
  test/mount workflow; no early package-scan replacement was validated.

## Pending candidates / historical failures

- `patch_lift_dex.py` is explicitly blocked. Its original in-place string change
  broke sorted DEX string IDs and caused class-loading failure. Do not reuse the
  old classes5-lift-fixed.dex or first Settings trial archive.
- Native v0.1 RC-only test was ineffective because init had already parsed RC
  before the Magisk mount. Installed v0.2 uses the exact entrypoint policy grant.
- Property-only PBAP v0.1 is superseded by the same-ID combined PBAP v0.2.
- `patch_pbap_harddelete.py` builds v0.3 DEX ONLY: syncadapter deletion removes
  old PBAP cache tombstones within the same account selection. Not packaged,
  installed or tested; current v0.2 leaves397 tombstones after a successful397
  record refresh. Never claim this pending candidate is stable.
- `build_charger_policy_trial.py` produces a policy-only test; not installed.
  No charger-mode test yet. Original charger/helper payloads are guarded by hash.

## Rollback

Disable the relevant ID and reboot: `fixo_v9_native_runtime_trial`,
`fixo_settings_confirmed`, or `fixo_v9_pbap_client`. This restores original v9
payloads and boot policy. Preserve the ZIPs and logs. Do not enable the failed
Settings/native v0.1 archives. No HFP/Dolby audio trial was resumed.
