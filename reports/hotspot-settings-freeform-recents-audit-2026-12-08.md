# 热点、Settings 小窗与最近任务卡片：离线核对

日期：2026-12-08。用户正在刷机，本轮没有 ADB、设备读取、安装、重启或 ROM 树修改。仅记录和静态对照，不制作修复包。

## 热点

用户已实测 Wi-Fi 共享通过，标记为已验证。

现有 OPSynergy 反编译 `PersonalHotspotHelper.getComponentInfo()` 按 `EntranceUtils.isSupportTelephony()` 切换“个人热点”/“Wi-Fi 共享”的标题；后者读 PackageManager 的 `android.hardware.telephony` 声明，并不直接探测实体基带。入口启动 `com.oplus.wirelesssettings/com.android.settings.SettingsActivity` 的 `android.settings.OPLUS_WIFI_AP_SETTINGS`。

这是该构建原有命名逻辑，不能由标题判断实体基带能力，也不能据此认为它必须随通信共享联动。尚未测试借用手机网络后再次通过热点转发；不扩展本次通过结论。

## Settings 不支持小窗：只登记

用户要求暂不修。记录现象：Settings 不能进入 OPlus 悬浮小窗。

`C:/Users/GY/Documents/GitHub/temp/settings-v7-res/AndroidManifest.xml` 中，应用级及主页面 `com.oplus.settings.feature.homepage.OplusSettingsHomepageActivity` 没有显式 `resizeableActivity=false`；部分其他 Activity 确实声明 false，但不能代替主页面的结论。不能归因为“整个 Settings 在 Manifest 禁用了缩放”。尚未追完系统小窗策略、黑白名单及当前运行时判定，不声称已定位原因。本轮不改 Manifest、系统策略或白名单。

## 用户补充的后台卡片现象

不是重复任务卡片。用户描述：最近任务列表其他正常，小窗应用的画面嵌在圆角白色外框中，左右有白色 padding，应用画面高度比白框稍高一点。没有设备采样，本轮不将视觉描述当成已测量的像素尺寸。

## 原版与 v9 代码对照

原版 APK：`C:/Users/GY/Documents/GitHub/temp/v9-solidification-20261206/launcher.apk`，SHA-256 `5ee1555fd478024ae33c91057606eb6462dc26007c1c770bdcb409ae937f2eb9`。与同目录 `OplusLauncher-v9.apk` 对照。本地原 Launcher 解包记录版本 16.4.28 / 160040028。本结论不代表所有 OxygenOS 版本。

仅定向反编译相关类，产物及逐方法对照 JSON 在 `out/freeform-recents-audit-20261208/`；未重复解包整个 APK。

| 类 | 对照结果 |
|---|---|
| `com.android.quickstep.OplusRecentTasksListImpl` | 定向反编译文本完全一致 |
| `com.oplus.quickstep.data.OplusRecentTasksFilter` | 完全一致 |
| `com.android.quickstep.views.TaskThumbnailView$PreviewPositionHelper` | 完全一致 |
| `com.android.quickstep.views.OplusTaskThumbnailViewImpl` | 只有 `calculateCornerRadius()` 改为调用原方法与固化 helper，并新增重命名后的原方法；其他方法一致 |

原版的具体绘制链：

- `TaskThumbnailView$PreviewPositionHelper` 读取 `ThumbnailData.windowingMode`、`flexibleWindowMode`，委托扩展计算缩放。
- `PreviewPositionHelperExtOplusImpl.calculateThumbnailScale()` 委托 `IrregularPreviewHelper.calculateThumbnailScale()`。
- `IrregularPreviewHelper` 对 `OplusTaskUtils.isThumbnailNotFullScreen()` 选择不同缩放公式，在 `calculateThumbnailPositon()` 和 `clipIrregularCanvas()` 按快照类型处理位置及裁剪。
- `OplusTaskThumbnailViewImpl.drawOnCanvas()` 根据上述快照模式、裁剪 inset、透明状态等决定是否绘制 `mBackgroundPaint`；`resetDrawPath()` 也有对应模式分支。因此原版本来就有“卡片背景 + 不同尺寸的应用快照”的表示方式，并非强制让每种小窗快照铺满普通卡片。
- `OplusRecentTasksListImpl.loadTasksInBackground()` 调用 `OplusRecentTasksFilter.filterTaskInfo()`，随后 `filterTask()` 处理嵌入任务等。在已查过滤器中没有仅因是小窗就一律排除的判断。上游系统提供的任务列表、运行时配置和其他版本仍可能不同，不能据此宣称原厂所有小窗任务都必定显示或隐藏。

现有 `com.fixo.rom.RecentsCorners.thumbnail()` 没有按小窗模式排除，故圆角统一修复可能影响这种卡片的角形。它不改任务列表、快照缩放或背景绘制；不能仅凭此排除圆角与原有裁剪配合后的视觉问题。

## 结论与后续边界

1. 热点标题切换是此版原有逻辑，Wi-Fi 共享用户已验证。
2. 原版本来就具备非全屏快照和卡片背景分开绘制的逻辑；左右留白本身不足以证明故障。当前无法确认用户所说的高度超出、白边及边角组合是否原厂也存在。
3. 未找到“所有小窗应用都从最近任务消失”的通用规则；用户看到的视频版本、机型、窗口状态未知，不能用来覆盖本地代码证据。
4. 后续若修后台卡片，优先对照同一应用同一窗口状态的原版与统一圆角补丁，记录快照尺寸、卡片矩形、缩放/平移及背景裁剪路径。暂不通过隐藏任务掩盖显示问题。
5. Settings 不支持小窗与本条卡片表现均登记待办，本轮没有修复它们。
