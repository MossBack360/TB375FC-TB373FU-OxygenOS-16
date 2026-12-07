# v9 full ROM build — 2026-12-07

The owner stopped HFP repair and explicitly selected a full v9 ROM package.
No further device repair or flashing is authorized by this build task.
The cancelled tone-probe host watcher had exited; its remaining
HfpOutputToneProbe process was stopped. No other device changes were made
after switching to packaging.

## Frozen input and scope

- Linux tree: `/home/gy/fixo-rom/v9-stage-20261206` (persistent WSL storage).
- Windows build root: `temp3/OxygenOS_16.0.5_TB373FU_TB375FC_v2/v9-build`.
- Complete firmware/tool reference: sibling `v8-build/full-return-2026-12-06`.
- Build all three changed EROFS images using the same tool/settings/UUIDs as
  v8; retain original vendor and DLKM images. Physical super stays9663676416
  bytes, with main_a/main_b limits9661579264. No GPT/preloader resize.
- Preserve the staged ROW/account/weather, card/capsule, telephony/SMS,
  charger, ZRAM, volume/Recents/mosaic and Marvels configuration changes.
- HFP/charging protection native integration remains unfinished. Include the
  preserved HFPv0.2, Bluetooth compatibility APK, charge protectionv0.8 and
  fast-charge display APK as optional packages with Vector. Do not bake this
  session's failed mode2/mode3/software-volume experiments into the ROM.
- Keep downloaded boot/vendor_boot/init_boot and optional kernel arrangement
  identical to the v8 full-return package. No untested kernel replacement.

## Completed preflight

`prepare_build.py` added explicit packing metadata for new init/RRO files,
updated the split-policy digest, and compiled the complete policy with actual
vendor34.0 inputs extracted read-only from the unchanged vendor image.
Merged policy SHA256:
`594c1585c980708cb23d024bf36973a66572e56cb85557848210f9a2dec46b03`.
Same `-N` compatibility mode as v8; not a strict neverallow pass. No active
precompiled policy exists in vendor/odm (only `.bak` copies), so do not claim
that an active stale precompiled policy was proven to cause an earlier bug.
Nine shell scripts passed syntax checks.

SystemUI/Launcher retain byte-identical original signer blocks and ZIP entry
sets. Only the planned DEX entries differ; SHA1/Adler32/file-size checks and
16KiB/4-byte APK alignment pass. The edits are not generally valid standalone
signed APKs; use the existing system-partition scan arrangement. First boot
and actual feature behavior remain unverified.

Source for split-policy digest generation:
https://android.googlesource.com/platform/system/sepolicy/+/49806a1067234dad8446a02997f2f71b4a488736/Android.bp

## Build pipeline / current work

`patch/v9-solidification/build_images.sh` is running from the v9 build root.
Product6365184 bytes, system_ext1278955520 bytes and system5809012736 bytes
have been generated; filesystem readback checks follow. The incomplete full
package skeleton is `full-package-2026-12-06.building`, deliberately without
v8's super. Only immutable unchanged image payloads use same-volume links;
tool configuration and editable files are independent copies.

After successful filesystem checks: assemble super, validate LP metadata and
partition content, then run `finalize_full_package.py --date 2026-12-07`.
Intended final folder: `full-package-2026-12-07`.
Intended ZIP: `OxygenOS_TB375FC_v9_full_2026-12-07.zip`.
Both remain test candidates until the owner boots them. The full package
verifier enforces27 A-slot selections, Download Only, unmodified scatter
layout, no selected preloader/userdata/efuse and per-file hashes.

This report will be updated with final validation and hashes when complete.

The first super assembly was deliberately interrupted during output because
libsparse's 4KiB DrvFS reads/writes were slow. Its partial sparse image and log
are retained with `slow-incomplete` names and are never packaged. The same
inputs and LP parameters are assembled in WSL ext4, then bulk-copied back to
E. `validate_super.py` verifies the copied raw super's SHA and roundtrips all
seven active partitions. This is an I/O placement change, not a ROM change.

The preflight policy digest supersedes the earlier staged-file manifest's
digest entry; its exact updated file is also mirrored in staged-overrides.

## Completed image validation

EROFS full readback checks succeeded for all three rebuilt images. Raw super
is9663676416 bytes; active logical total8944500736 bytes. All seven active
partitions extracted from the packed image match the source SHA256 exactly,
including unchanged vendor/DLKM. LP geometry remains unchanged.

| Artifact | SHA256 |
|---|---|
| system_a | 246032a93d43f6cd319317d2c7eff33e07a71e25af0b96f79c220d75681aaa2d |
| system_ext_a | f942a644e1f2d17b9488b11753415e7f2a3fda1c401262d86b0f733c38272dc5 |
| product_a | 9886028f831f722b8f388e15ae1cf00d6a6a1fb7ed380d32a289c2c4a62a1dfd |
| raw super | 09696be74c1c1bb875ba478cad0682f0113e14d38631959168cc6337e032ccea |

Raw/sparse images stay outside Git. `preflight/super-roundtrip.json` and the
full package's build-report preserve all seven partition hashes.

## Delivered full package

Final directory under the build root: `full-package-2026-12-07`.
ZIP: `OxygenOS_TB375FC_v9_full_2026-12-07.zip`,8740822607 bytes.
ZIP SHA256: `758a2681ce41e15158b9b952299274607e88bce80b7059c24f6ff9d2cce2d091`.
Full ZIP CRC and forward-slash entry checks passed. The manifest checks89
payload files,27 A-slot selections, unchanged scatter hashes and Download
Only. No preloader, userdata, lenovocust, lenovoraw or efuse selection.
An inherited SP Flash history pointing at v8 was caught by the verifier and
moved outside the package; the preparation script now excludes it.

`BUILD_RESULT.json`, the ZIP SHA sidecar, package-manifest, SHA256SUMS and
build-report are saved next to/in the deliverable. The previous not-ready
marker is archived as a historical staging record. No tablet flashing or
native first-boot test was performed; release status remains local test
candidate. No failed Dolby or latest HFP audio experiments were baked in.

Final source checkpoint includes only packaging scripts and reports, never
the proprietary firmware/APKs, policy dumps or generated images.
