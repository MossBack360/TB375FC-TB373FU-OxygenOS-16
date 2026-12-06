# Automatic brightness: curves versus AI model — 2026-12-06

Read-only audit, no settings/property/UI changes, no hooks or packages installed, no artificial training points. Live JARs copied from device: services.jar SHA25665411052a60693ca2fa8af398b135e9ae910fb340d222e54d61de2c1e1fecbb3; oplus-services.jar SHA256790c0fcccd3f0cc31389a25e55bae523d34a9de92e94e1fb9a09207f28c3b529. Raw dumps, private decompilation and native binary retained locally under out/auto-brightness-ai-audit-2026-12-06, not committed.

## Two separate mechanisms exist

1. Ordinary user-adaptive spline: OplusAutomaticBrightnessController.handleBrightnessByUser -> notifyDragInfo -> OplusDisplayBrightnessModel.drag -> OplusDisplaySplineManager.drag. User adjustment in automatic mode calculates deviation from default lux/nit curve, builds drags spline and stores a point in Settings.System brightness_drag_point. OplusDisplaySplineManager.getCurve prefers drags if present, else default. It is mathematical curve modification, not proof of a trained neural network. Controller has explicit reset policies: scheduleResetDragSpline uses ro.display.brightness.drag.reset.interval, default TimeEvent.DEFAULT_TIME_TEN_MINUTE after screen-off; other conditions may also reset it. Startup onAmsReadyLocked can restore stored point if brightness-bar override feature is off. Static support confirmed, live manual-drag response not tested in this audit.

2. Dedicated AI brightness: OplusFeatureMarvelsBrightness.postProcessing checks OplusDisplayGlobalConfig.getMarvelsAIBrightnessSupport and calls ORBrightnessMarvels.getMarvelsBrightness. ORBrightnessMarvels.init gates initialization on that same support flag. With support enabled it starts ORBrightnessMarvelsHandler and file manager; loadTheCoreComponent also needs data collector, qualifying-user state (isAnnoyedUser) and prepared files. ORBrightnessMarvelsApi static initialization System.loadLibrary("AIBrightness"), native fetch; model callbacks update predictive feeling offset which changes target nit. Separate from basic drag spline.

Native /system_ext/lib64/libAIBrightness.so exists,518352bytes. Exported names include AdaptiveBrightness::PredictResults, PassBackForMonoPredict, PassBackForMonoModelTrain, ModelTrainner::Train, SelectTrainData and FileManager::WritePredictTable2File. These prove implementation for local training/prediction exists, not which exact learning algorithm, accuracy, or active use. No claim of a neural network/TensorFlow/LLM.

## Current runtime evidence

- system screen_brightness_mode=1, ambient light sensor tcs37013_als recognized and OplusAutomaticBrightnessController present.
- brightness_drag_point currently null. This is a snapshot, not proof personalization is broken. No manual adjustment or light-change experiment performed.
- Current dump taken with screen OFF. mAutoStrategyEnable=false and no active AOSP short-term model do NOT prove automatic brightness disabled while screen ON. Do not interpret vendor raw backlight units5946.993 etc as AOSP 0..1 errors based only on this dump.
- OplusFeatureBrightnessBarController on=false; auto=false. This is the optional bar controller, not the main screen auto-brightness switch.
- OplusDisplayGlobalConfig initializes mMarvelsAIBrightnessSupport=false. Checked /system_ext/etc/display_brightness_config_common.xml, default.xml, /my_product/vendor/etc/display_brightness_config_P_7.xml and P_7_2.xml: no MarvelsAIBrightnessSupport entry found. No /data/system/display_brightness_config* override found. This supports feature off by inspected config, not an in-process getter measurement.
- /data/oplus/multimedia/brightness/Marvels and samples directory absent.
- system_server PID1314 maps did not contain libAIBrightness.so; process/thread listings no ORBrightnessMarvelsHandler. Search truncation is considered: /proc/task comm limited length, hence search ORBrightness plus full ps-A-T. No active model path evidence.
- AiCurveManager in dump is part of color/eye-protection, not proof brightness ML is active. Its uninitialized state must not be conflated with the brightness predictor.

## Conclusion and test boundary

Actual AI-brightness training/prediction code and library are present. Current evidence supports ordinary adaptive curves, with the dedicated Marvels model not active at the sampled state/build configuration. This does not establish a port regression or that OEM enabled the feature on this tablet. No model learning effectiveness has been tested, and prior curve/sensor tests are not AI validation.

If owner wants verification next: keep automatic brightness on, stable lighting, adjust via normal slider once; read brightness_drag_point and drag spline before/after to validate ordinary personalization, then restore original preferred brightness normally. Dedicated AI should not be force-enabled merely by adding one flag: check qualifying-user logic, data preparation, feature gating, native library behavior and defaults first. Do not write fabricated model data or override model predictions.
## Original-flag trial interrupted by owner

Prepared and installed same-ROM config-only module fixo_ai_brightness_trial v0.1. Exact base common XML SHA212961e3f8fce264681f275683971d1e34df43eff58258fb16626c77e60df275; adds only <MarvelsAIBrightnessSupport>1</MarvelsAIBrightnessSupport> under root; payload SHA132ebe5bb8d272af0eb51e4695c8dde8d99ad02eb90bbae400cf129b7f32ff63. ZIP SHA552983475bd5b970f9315be9796cf8dc67845c378c40a0777b41d561cd0e560c. customize validates base/current hash, no service script or policy edits. Preserves all brightness curves.

Owner then said WAIT, wants to search whether this is an official tablet feature before using it. Stop activation tests. Created /data/adb/modules/fixo_ai_brightness_trial/disable and rebooted to restore original config. No user qualification state, training history or model files manually fabricated. Native model startup / effectiveness NOT validated; do not list trial as stable. Frame library/data collector availability is static compatibility evidence, not proof official OOS tablet enables this feature. Search names: MarvelsAIBrightnessSupport, ORBrightnessMarvels, libAIBrightness.so. Await owner's decision; do not re-enable on your own. Archive under out/auto-brightness-ai-flag-v0.1-2026-12-06.
Rollback verified: sys.boot_completed=1, disabled module marker present, live common XML restored to original SHA212961e3f8fce264681f275683971d1e34df43eff58258fb16626c77e60df275. Stop AI activation work pending owner decision.
