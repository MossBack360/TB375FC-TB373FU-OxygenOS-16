# Remote Control and freeform corner ROM staging (2026-11-25)

The owner confirmed Remote Control v0.3 reaches the Windows login screen and requested these two tested modules be staged in the existing v5 ROM tree before the final rebuild. This is file-tree staging only; no EROFS or super image has been built or flashed.

## Inputs and cause

- `fixo_remotecontrol` v0.3-test archive SHA-256 `7c81f2def0989cd107d244fad1002765cb88c08567d1fbf4830345ee3528577d`. v0.2 mounted only `RemoteControl.apk`. Its same-account connection crashed at `dlopen failed: library "libplugin_interface.so" not found`. v0.3 carries all nine original APK ARM64 libraries at the system-app native library path. On the tablet, `libplugin_interface.so` loaded successfully and the connect callback returned `true`.
- `fixo_freeform_fallback_radius` v0.6-current-base-test archive SHA-256 `304859f0c6ecd08920dee7c85dcd96b0814b9a41d0fa292884a63ae3672d7d43`. The live `/system/framework/oplus-services.jar` SHA-256 is `790c0fcccd3f0cc31389a25e55bae523d34a9de92e94e1fb9a09207f28c3b529`, matching this archive. The user identified it as the latest tested corner patch. It changes the freeform cancel-end corner behavior; it does not replace SystemUI.

## Staged paths

Tree: `temp3/OxygenOS_16.0.5_TB373FU_TB375FC_v2/v5-build/filesystems/system_a/system_a/system`.

- `framework/oplus-services.jar` replaced with exact v0.6 payload. Baseline SHA-256 `54fde217f7b0e3cddeb0ff5a0ae9f6d13ce1314e502e7e6fb12adbd660a91cd4` saved as `v5-build/originals-before-v5/oplus-services.jar.before-freeform-v0.6`.
- `priv-app/RemoteControl/RemoteControl.apk` and `priv-app/RemoteControl/lib/arm64/*.so` (nine original libraries) copied from v0.3. APK SHA-256 `12db0cc2faa939f68f6cff3c99d4d3f838b24c3629092012718a54eea3a06470`, matching the tablet.
- `etc/permissions/privapp-permissions-fixo-remotecontrol.xml` copied from v0.3.
- Exact fs_config and both file_contexts lists updated for the eleven new files and their three parent directories. No duplicate entries were found.

Staging is reproducible with `patch/stage_remotecontrol_corner_rom.py`; it checks both archive hashes, protects an unexpected JAR, and keeps the original backup. The v3 original A-side images occupy 8,574,939,136 bytes of the 9,661,579,264-byte A-side group, leaving about 1.09 GB before this addition. Final compressed image capacity still requires the image-build check.

## Remaining verification

The live v0.3 module was checked through the Windows login screen. Remote input after Windows login and this staged ROM without Magisk have not yet been tested. Keep the archive in the test folder until that check; do not confuse it with the superseded v0.2 archive. The v5 workbench still has other native-init validation requirements recorded in `BUILD_NOTES.md`.
