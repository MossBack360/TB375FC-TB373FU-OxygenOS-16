# OxygenOS About Device card v0.3

The current signed Settings APK remains unchanged. The RRO in `out/about-card-oos-v0.3-2026-12-05/fixo-about-card-oos-v0.3-test.zip` replaces the OOS16 tablet's `device_ota_card_bg_16_land` and related card drawables, as well as the video final-frame/placeholder drawables.

Source artwork is the archived OxygenOS OTA-derived resource set inside `out/settings-blue-red-card-confirmed-2026-09-08/Settings-global-polish-blue-red-card.apk`. The one-off build script used during the trial is `C:/Users/GY/Documents/GitHub/temp/build_about_card_v02.py` (despite its name it builds v0.3). Its local `AndroidManifest.xml` declares a static overlay for `com.android.settings`, priority 999. `aapt2` compiled and linked the RRO, and `apksigner` verified it. ZIP paths were checked for forward slashes.

The previous v0.1/v0.2 trials missed `getTopDrawableBg()`'s stable card resource. The installed v0.3 screenshot after the startup animation showed the official red/blue OxygenOS card.
