# iPhone card, camera notifications and RAM status — 2026-12-05

## Camera notification control

The current camera is `/system/priv-app/ZuiCamera/ZuiCamera.apk`, `com.zui.camera`, target SDK 33. Its requested-permission list does not contain `android.permission.POST_NOTIFICATIONS`; `cmd appops get com.zui.camera POST_NOTIFICATION` returned `ignore`. Settings therefore has no notification permission to grant via the grey control. This does not affect photo capture. No camera APK was modified.

## iPhone card

The live `OPSynergy.apk` decompilation at `com.oplus.linker.entrance.scan.MetaDataScanner.filterCommunicationSharingActivity()` removes `IphoneLinkActivity` unless `p3.b.m()` returns true. That function first checks `oplus.software.radio.hfp_comm_shared_support`, then calls `OplusTelephonyManager.isHfpCommSharedSupported()`. The framework method calls the registered `oplus_telephony_ext` Binder service. Root Binder transaction 194 with `com.oplus.linker` returned boolean `1`; shell UID 2000 was denied the OPlus PHONE permission, while the app package has it granted. Thus the phone-extension backend does advertise support, and the missing feature line is the observed blocker.

The old separate `fixo_iphone_feature_trial` attempted to bind `/my_product/etc/extension/com.oplus.oplus-feature.xml`, but `/proc/self/mountinfo` showed that `fixo_virtualcomm_backend` subsequently bound its own runtime feature table over the same path. The separate module was disabled again. A v1.4 upgrade of `fixo_virtualcomm_backend` adds the HFP line to its existing merge loop; no JAR, APK, or other module payload differs from v1.3. The installer guard was extended to accept the exact SHA-256 of the already-mounted v1.3 telephony JAR during upgrade.

After reboot, `/data/adb/modules/fixo_virtualcomm_backend/module.prop` reported v1.4, its `post-fs-data.log` recorded `hfp_comm_shared_support=added` and `feature_table=bound`, the live XML contained the line, SystemUI and Settings were running, `IVirtualComm` remained registered, and the 4 GB ZRAM backing device remained `/dev/block/loop48`. The user-visible Device Connect card still requires an unlocked UI check. No iPhone/OnePlus phone pairing test has been done.

Trial ZIP: `out/virtualcomm-iphone-feature-v1.4-2026-12-05/fixo-virtualcomm-backend-v1.4-iphone-feature-test.zip`.

## RAM optimization

Settings' `RamCompressUsageFragment` reads actual per-process `Debug.MemoryInfo.getTotalSwappedOutPss()`; after this boot, `dumpsys meminfo com.android.settings` showed `TOTAL SWAP PSS: 242 kB`. The label “memory status good” is a fallback without stored optimization history, not a direct UFS writeback counter. `/sys/block/zram0/backing_dev` is `/dev/block/loop48`; `bd_stat` remains `0 0 0` this boot, while an earlier forced test changed the counter. The UI is connected to Android swap accounting, but its label does not report the ZUI writeback process.

## Settings crash coverage

The last smoke run opened 10 priority entry points and found no fatal Settings crash. It did not click every nested Settings option. This distinction should be preserved in release notes.
