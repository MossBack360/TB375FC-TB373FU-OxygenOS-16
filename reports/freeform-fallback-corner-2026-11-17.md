# 不支持浮窗的应用缩放预览圆角过大（2026-11-17）

## 现象与证据

- 在 Settings 的显示页面使用多指缩放时，页面先缩小，四角显得过圆，随后提示 `This app does not support floating windows` 并恢复全屏。用户确认问题只在缩放预览阶段；恢复后的截图四角正常。
- 复现录屏：`out/freeform-fallback-corner-2026-11-17/five-finger-fallback.mp4`。同目录另有 `contact.jpg`、抽帧和过滤日志；这些二进制材料不入 Git。
- 这是多指浮窗手势的 fallback 路径，不是 Chrome PiP 圆角，也不是 SystemUI 底角拖拽的 `SpringDragManager` 路径。

## 代码定位

当前设备 `/system/framework/oplus-services.jar` 的 SHA-256 为 `54fde217f7b0e3cddeb0ff5a0ae9f6d13ce1314e502e7e6fb12adbd660a91cd4`，与 v5 解包树同名文件一致。已有 OxygenOS 反编译树：`work/oxygen-opd2203-oplus-services-decoded/smali_classes2/com/android/server/wm/OplusFullScreenToFlexibleTask.smali`。

- 构造函数约第 181–183 行把 `mCornerRadius` 写死为 `0x16`，即 **22dp**。
- `setScaleAndPosition(FII)V` 约第 4265–4277 行将该值通过 `Utils.dip2px()` 转成像素，再调用 `SurfaceControl.Transaction.setCornerRadius()` 作用于 `mFullScreenTask` 的 Surface。设备 400dpi 时约为 **55px**。此处没有读取 `ro.oplus.display.rc.size`。
- 同一类的 `fourFingerScaleMove` 在任务不支持浮窗时显示禁止提示，随后执行回退；因此设置页面仍会经过缩放和圆角裁剪阶段。
- 该类 `reparentFlexibleTasks()` 还有一次 `setCornerRadius()`，但它取自 `ITaskExt.getCornerRadius()`，不能把它和上述 22dp 常量混为一谈。
- ColorOS OPD2601 对应类构造函数也写 `0x16`，因此目前不能称为 OxygenOS 独有代码错误。可能是这一厂商默认视觉参数与 TB375FC 的过渡圆角不匹配。

## 结论与下一步

**最强候选**是多指缩放预览的独立 22dp 圆角，比这台设备已采用的 26px 过渡圆角明显大。静态代码解释了为什么返回全屏后恢复正常，但还没有通过单值 A/B 证明它是唯一原因。未修改设备或制作补丁。

下一次最小实验只改 `OplusFullScreenToFlexibleTask` 的这个常量，例如由 22dp 改为约 10dp（400dpi 下约 25px），同时保留 `ITaskExt.getCornerRadius()` 和其他手势代码。验证 Settings fallback 预览圆角及支持浮窗应用的正常缩放；如果仍过圆，再追任务父层裁剪。该类运行在 `system_server`，修改前必须保留可回退的原 JAR 与安全启动路径。

## 2026-11-18 单值试验

- 试验目录：`out/freeform-fallback-radius-10dp-2026-11-18/`，模块 ZIP：`fixo-freeform-fallback-radius-v0.1-10dp-test.zip`。
- 输入 JAR 精确匹配上述 SHA-256。补丁脚本仅在 `classes2.dex` 中该类构造函数把 `const/16 v0, 0x16` 改为 `const/16 v0, 0xa`，并更新 DEX 校验和；最终 ZIP 中仅 `classes2.dex` 条目内容变化，大小不变。输出 JAR SHA-256：`dafc33c99bc38ec9d8d27d68a2cef2d00da6483e257b931b2f935ffa17358e83`。
- Magisk 模块 ID `fixo_freeform_fallback_radius`，安装脚本核对原包哈希，开机脚本具备 180 秒未完成启动时自动停用的保护。模块已刷入并重启；挂载后的 JAR 哈希与输出一致，`sys.boot_completed=1`，`system_server`、SystemUI、Settings 进程稳定。
- 用户视觉回归尚待确认。本试验不纳入稳定安装或 v5 ROM 树。

## 2026-11-18 用户回归与第二轮试验

- 用户确认 v0.1 的 10dp 修好了原先“圆角过大”，但缩放时四角出现黑线；支持浮窗的应用也有黑线。切最近任务时的短暂圆角跳变在该补丁之前已经存在，不归为 v0.1 回归。
- 录屏 `out/freeform-fallback-radius-10dp-2026-11-18/fallback-blackline2.mp4` 记录了 Settings 缩放的黑色边界。当前不能仅凭视频断言黑线来自哪个 Surface；它与 10dp 值显著相关。
- 父类 `OplusFourFingerAnimationBase` 的 `mCornerRadius` 用 **16dp** 初始化；子类 `OplusFullScreenToFlexibleTask` 原为 22dp，v0.1 改为 10dp。两层半径失配是待验证假设。
- v0.2 仅把同一处常量改为 16dp，保留相同模块 ID 升级。试验目录 `out/freeform-fallback-radius-16dp-2026-11-18/`，输出 JAR SHA-256 `2c8204f48143245ba4fd8a9c1ac17aba84733ba32bb33a3885bc9e74a6ae146f`。已安装并开机，设备挂载哈希、系统服务与 SystemUI 正常；等待用户在 Settings 和支持浮窗的应用中验证黑线和圆角大小。

## 2026-11-18: unsupported-app end cleanup (v0.4 trial)

- v0.3 was built from an older decompile tree and caused a system_server NoSuchMethodError (`ITransitionExt.getFlexibleTaskInTransition`). It was disabled and the device recovered. Never reuse that JAR.
- v0.4 was rebuilt from the exact current `oplus-services.jar` (original SHA-256 `54fde217f7b0e3cddeb0ff5a0ae9f6d13ce1314e502e7e6fb12adbd660a91cd4`). Class, method, field and string counts match the original DEX.
- Change: in `OplusFullScreenToFlexibleTask.resetOtherSurface(Transaction)`, after reparenting the fullscreen Task, clear its temporary corner radius to 0 only if `mSupportPs` is false. The normal 22dp animation and supported freeform path are unchanged. `resetOtherSurface` runs from `resetAll`, reached after `mScaleEnd` and `mFlexibleScaleEnd` when unsupported.
- Trial ZIP: `out/freeform-unsupported-end-reset-current-v04-2026-11-18/fixo-freeform-unsupported-end-reset-v0.4-test.zip`. Installed JAR SHA-256 `43b137030aa000f72281991f06804185c235a836b8e70aea0059be3b76ddc438`. Boot completed; system_server PID 1313 and SystemUI PID 2315 remained stable across checks.
- Visual result is pending user verification. The recents corner jump may come from the task Surface retaining the gesture's 22dp corner after reparenting; this is a static-code hypothesis until the visual test.

## 2026-11-18: supported-app early cancel (v0.5 trial)

Owner reports that a freeform-capable app can reproduce the same corner artifact when a slight multi-finger pinch is released before the Home background appears. The lower left/right drag handle also disappears in a blocky, mosaic-like way during scaling; that is a separate visual issue and was not modified.

Static trace: `OplusFourFingerAnimationBase.fourFingerScaleEnd()` takes the spring-back path when `mMoving=false`. `OplusFullScreenToFlexibleTask.setScaleAndPosition()` assigns a 22dp temporary corner to the task Surface. `resetOtherSurface()` reparents the task at cleanup but stock never clears this temporary corner. The v0.4 trial only cleared it for `mSupportPs=false`, leaving the supported early-cancel path untouched. This also plausibly explains the corner jump on entering Recents after a pinch, but user validation is pending.

v0.5 extends the v0.4 cleanup condition to `!mSupportPs || !mMoving`, leaving the animation values and successful freeform path unchanged. Built from the exact original JAR decompile; only `classes2.dex` differs from stock, DEX checksum verified, class/method/field/string counts match stock. Output JAR SHA-256 `16275bc273b42f8787458ccf8ca4bf9d0432250be5d149d222715d0ca7c6498d`; trial ZIP `out/freeform-cancel-end-reset-current-v05-2026-11-18/fixo-freeform-cancel-end-reset-v0.5-test.zip` SHA-256 `034ee7f58c86b60874daf8906e3a24bd7203e484cead9ddaafd02c0abef222a1`. Installed under the same module ID. Boot completed; mounted JAR hash matched; system_server PID 1320 and SystemUI PID 2311 remained stable after 8 seconds. Visual result pending owner test.

Handle trace is inconclusive. `FlexibleTaskController.updateFlexibleTaskCaptionVisibleIfNeed()` delegates to `FlexibleCaptionView.updateFlexibleTaskCaptionVisible()` and its animation helper; the handle may also be a separate surface affected by task scaling. Do not alter the handle fade until a focused visual capture identifies which layer is pixelating.

## 2026-11-19: cancel-end timing fix v0.6 confirmed, temporarily disabled

The owner confirmed that v0.6 fixes the delayed corner rebound on a freeform-capable app. v0.5 log on 2026-11-19 showed a supported app `mMoving=false` release at 06:42:23.901, scale animation end at 06:42:24.256, then timeout reset at 06:42:24.903. The v0.6 trial extends `OplusFourFingerAnimationBase.resetAllOnScaleAnimationEnd()` to treat `!mMoving` as cancel alongside `!mSupportPs`, while preserving the existing `mScaleEnd && mFlexibleScaleEnd` gate. On v0.6, an observed release at 06:46:35.690 reached animation end and reset at 06:46:35.778, without the timeout. v0.5's `resetOtherSurface` conditional corner clear remains.

v0.6 ZIP: `out/freeform-cancel-end-reset-current-v06-2026-11-19/fixo-freeform-cancel-end-reset-v0.6-test.zip` SHA-256 `304859f0c6ecd08920dee7c85dcd96b0814b9a41d0fa292884a63ae3672d7d43`; payload JAR SHA-256 `790c0fcccd3f0cc31389a25e55bae523d34a9de92e94e1fb9a09207f28c3b529`. Only `classes2.dex` differs from original; DEX checksum and original ID counts verified. It booted stably with system_server PID 1325 and SystemUI PID 2317. This is confirmed for the supported-app early-cancel corner rebound, not for all freeform gestures.

v0.7-v0.9 indicator experiments are rejected. In v0.9 the exact multi-finger `0 -> 1` path skipped `notifyTaskStateChangedEnded()` completely: runtime logs no longer contained `FlexibleIndicatorAnimationSet`, its nested update callbacks, `Corner Alpha 0 -> 1`, or the indicator animation start. The owner nevertheless observed no visual difference in the lower-corner mosaic. Therefore the simultaneous FlexibleTaskIndicator VFX is not the visual source and must not be used as the final fix.

At the owner's request, the module ID `fixo_freeform_fallback_radius` was temporarily disabled to compare the lower-corner drag handle's blocky disappearance against the stock implementation. After reboot the live JAR returned to original SHA-256 `54fde217f7b0e3cddeb0ff5a0ae9f6d13ce1314e502e7e6fb12adbd660a91cd4`, boot completed, system_server PID 1307 and SystemUI PID 2297 were healthy. Await owner's handle comparison before enabling v0.6 again or changing the handle code.

The owner confirmed that stock also shows the blocky lower-corner handle disappearance when the Home background first appears. v0.6 was re-enabled and its mounted JAR hash verified. A second focused capture was saved at `out/freeform-cancel-end-reset-current-v06-2026-11-19/handle-mosaic-repro.mp4` (41.2 seconds, 2944x1840). The owner identified the second gesture as the relevant one because the handle was hidden during the first. Around 26.75 seconds, the dark lower-right arc remains visible on top of the fading app content; by about 27.25 seconds it has vanished while the rounded app boundary remains. This supports a separate handle visibility/animation timing issue, but the recording alone does not identify the owning Surface or method. Do not alter the confirmed v0.6 cancel-end corner fix based only on this visual clue.
## Bottom-corner handle mosaic: exact owner and trigger (2026-11-19)

The bottom-left/right arc handle is not a bitmap, `ImageView`, or the task's ordinary rounded corner. It is the flexible-task indicator VFX rendered directly on a task/scale leash:

`OplusFourFingerAnimationBase.forceIndicatorAnimation()`
-> `IOplusFlexibleInfoManager.notifyTaskStateChangedEnded(1, 2, 5)`
-> `FlexibleTaskIndicatorAdapter$2.notifyTaskStateChangedEnded()`
-> `FlexibleTaskIndicatorWindowManager.startStateSwitchAnimation()`
-> `IndicatorSurfaceHelper.prepareVfxParams()`
-> `SurfaceControl.Transaction.setVfxAnimation(leash, CornerParams)`.

Runtime log during the reproduction shows the VFX spring set being rebuilt exactly when the Home background first becomes visible. The rebuilt properties include corner appending, stroke width, radius, sweep angle, left/right fade, and especially corner alpha `0 -> 1`. This matches the blocky/mosaic disappearance seen around the handle in recording frame 28.

The static branch also exposes a likely omission: `shouldHideIndicator(preState, callSource)` handles call sources 3 and 4 only. Four-finger animation restores the indicator with `callSource = 5`, which falls through to `false`, sets the corner indicator to visible, and starts the complete state-switch VFX while the task leash is still being transformed. This is the first minimal patch point to test. Do not disable all flexible-task indicators or patch the native VFX renderer globally.

Candidate experiment: suppress/re-delay only the call-source-5 indicator state-switch animation until the four-finger transition is stable, then perform one final visibility refresh. This should preserve the normal bottom-corner drag handle.

### v0.7 call-source-5 trial

Implemented the smallest branch-only experiment by adding call source 5 to the existing `shouldHideIndicator()` packed-switch hide case. No timing, thread, native VFX, or ordinary corner-drag behavior was added or changed. The build keeps the confirmed v0.6 cancel-end reset; compared with v0.6 only `classes2.dex` differs. Trial ZIP: `out/freeform-handle-callsource5-v07-2026-11-19/fixo-freeform-handle-callsource5-v0.7-test.zip`, SHA-256 `6d3be638d6ba42d40828ae3ff9f6a0ab5d6758ccdcbd8619bcc19d281fbe8af1`. Payload JAR SHA-256 `3997c7cf2160fb1a444b090898988b93aff375a59d1440be03c9938f2bee8e3f`. Installed as module ID `fixo_freeform_fallback_radius`; boot completed and system_server/SystemUI PIDs remained stable at 1320/2311. Visual handle-mosaic result is pending owner verification.

Owner result: v0.7 did not change the mosaic. The post-test log corrected the trigger: the bad VFX is created earlier, during task state `0 -> 1`, while `FLAG_MULTI_FINGER_SWITCH_TO_CANVAS (0x8000)` is active. A new `FlexibleCaptionView` is attached and starts the corner state-switch animation with appending/stroke/radius/sweep and `Corner Alpha 0 -> 1`. The call-source-5 restoration occurs later and is not the defective stage. v0.7 is rejected and must not be reused.

### v0.8 multi-finger animation-state trial

Rebuilt from clean v0.6 (without the rejected call-source-5 edit). In `notifyTaskStateChangedEnded()`, the existing corner hide decision is overridden only while `OplusFlexibleWindowAnimationState.getSplitScreenAnimationState()` contains flag `0x8000`. This targets the exact runtime window shown in the log and reuses the stock hidden-indicator animation state. No native VFX, timing, or ordinary corner-drag path is changed. ZIP: `out/freeform-handle-multifinger-flag-v08-2026-11-19/fixo-freeform-handle-multifinger-v0.8-test.zip`, SHA-256 `f2674382a685bad417d545a547b058c664fdd38dfbbcd6ac26d0919c3c28b5b`; payload JAR SHA-256 `97cc3e672a877e15abd6607fd315013fd532e3565bfe4c84472ff2ba75496807`. Only `classes2.dex` differs from v0.6. Installed and booted with stable system_server/SystemUI PIDs 1316/2307; visual result pending.

Owner result: v0.8 still showed the mosaic. Runtime evidence explains why: the forced hidden left/right fade values reached 0, but `startStateSwitchAnimation()` independently forced overall `Corner Alpha` from 0 to 1 and rebuilt the geometry properties. Changing the visibility-state input cannot prevent this VFX construction. v0.8 is rejected.

### v0.9 direct VFX suppression trial

Rebuilt again from clean v0.6. For the exact combination `preState=0`, `newState=1`, and multi-finger-to-canvas flag `0x8000`, `notifyTaskStateChangedEnded()` now returns before `startStateSwitchAnimation()`. The newly created indicators are already initialized hidden, so this implements direct disappearance without running the defective radius/stroke/sweep/alpha animation. All other transitions retain stock behavior. ZIP: `out/freeform-handle-direct-skip-v09-2026-11-19/fixo-freeform-handle-direct-hide-v0.9-test.zip`, SHA-256 `de5560aa0c26e0e5da410f7d9763c4ac21f830e3064df56cef02a0a771a4ba59`; payload JAR SHA-256 `61cb2251c9b9f1b4c0051f6236b6f6eb52034612596a477a984ffef4556abccd`. Only `classes2.dex` differs from v0.6. Installed and booted with stable system_server/SystemUI PIDs 1326/2319; visual result pending.

## 2026-11-19 v0.11：底角指示器直接隐藏试验

- 已从实拍帧确认灰色四分之一圆弧对应 OPlus 资源 `flexible_task_bottom_left_indicator` / `flexible_task_bottom_right_indicator`，所有者是 `FlexibleTaskIndicatorWindowManager`，不是任务圆角或 `FlexibleCaptionView.mBottomHandleView`。
- 原路径 `hideLRIndicatorWithAnim()` 会调用 `AnimationHelper.startHideLRAnimation()`，逐帧改变绘制到任务 Surface 上的底角弧线几何参数；这与肉眼看到的马赛克式消失一致。
- v0.11 基于已验证的 v0.6，只将 `hideLRIndicatorWithAnim()` 改为直接提交左右指示器的最终隐藏状态并刷新，不修改 SystemUI，不修改任务圆角。
- 构建产物相对 v0.6 仅 `classes2.dex` 不同。
- 测试包：`out/freeform-indicator-instant-hide-v11-2026-11-19/fixo-freeform-indicator-instant-hide-v0.11-test.zip`
- ZIP SHA-256：`B110BC0E5F1A33F2702121B54F5E6DA17F5CBABAD8E2E61C1DC602BE320163E5`
- 挂载 JAR SHA-256：`62688DD65D723DD8A383BEAFCAB83DD4A1684FA1FF456324AF240BE1A20191D5`
- 已刷入并正常启动；视觉结果待确认。


## 2026-12-06：用户澄清异常范围、核对当前代码

用户澄清：五指缩放时并非只有底角手柄马赛克，而是整个应用界面先出现像素化/马赛克，再叠白色蒙版；手柄只是一起受影响。这是用户新的视觉描述，尚未进行新录屏或动态验证。旧文中将原现象直接归因于手柄几何动画的判断应降级，不能继续当作已证实根因。

只读核对当前 /system/framework/oplus-services.jar SHA-256：790c0fcccd3f0cc31389a25e55bae523d34a9de92e94e1fb9a09207f28c3b529，与已确认的 v0.6 完全一致；并非 v0.7～v0.11 手柄隐藏实验。当前 SystemUI SHA-256：a4aa5664013ada9a87089a142b7d6f4a2328d62b2c5ddd22f16213dea7d339b1。当前 Magisk 及 Vector 启用列表均未发现手柄动画试验模块。因此当时确实做过手柄试验，但当前未保留这些手柄改动。

后续若继续，应检查多指缩放时整个 task/leash 的内容、预览/快照选择、降采样/模糊与白色遮罩事务及其时序，区分实际 app Surface 和快照/过渡层。当前不能仅凭描述认定模糊、截图压缩或某个函数为根因。本轮未修改设备或新增补丁。
