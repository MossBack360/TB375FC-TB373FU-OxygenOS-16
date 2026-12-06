# 全屏音量背景圆角 — 2026-12-06

## 实机结果
用户打开展开后的全屏音量界面，原模糊背景四角过大；安装试验模块、重载 SystemUI 后，用户回复“我看过了，是对的，成功”。
仅记录此视觉结果为用户确认。当前采样未取得独立的 FixoVolumeCorner 命中日志，不把用户确认扩大为已验证每次调用或重启持久性；固化前应补一次命中/重启复核。

## 定位与最小修改
当前 SystemUI SHA-256：a4aa5664013ada9a87089a142b7d6f4a2328d62b2c5ddd22f16213dea7d339b1。
`com.oplus.systemui.volume.view.OplusVolumeDialogView` 的 `volumeDimensions$delegate` 从 `volume_vertical_row_radius` 读取滑条圆角，`initDialog` 的 attach 回调把同值传给 `VolumeBlurManager.getVolumePanelBackground(Context, boolean, View, int, float)`。
后者将传入 float 分别写到 BlurConfig 的四个角，作用于全屏背景。

试验使用 libxposed API 102，仅作用于 com.android.systemui；拦截上述 getVolumePanelBackground 的 float 参数，从现有 ro.oplus.display.rc.size 第一项读取 px。当前为 26,26,26,26，因此背景使用 26px。属性无效时保留原调用。没有修改滑条资源、getVolumeBarBackground、SystemUI APK、PiP 或 HFP 桥接。

## 安装与回滚
包名 io.github.mossback360.volumecorner，版本 0.1-test；Vector 已启用，作用域 com.android.systemui/0。
APK SHA-256：e85863578315a84702297f70fa0ec72210c2e97ed50a035cd45e0b288a80126d
回滚：Vector 禁用该模块后重启 SystemUI 或设备。原 SystemUI APK 未替换。
手动回归：横/竖屏展开和关闭面板，检查背景角与普通音量滑条；下次整机重启后复核。

## 后续固化
暂未写入 ROM 树。先补独立命中证据；确认后可在同一背景创建调用处改用独立显示圆角配置，不要全局修改 volume_vertical_row_radius，否则会改变滑条。

## 杜比任务暂停
用户明确不再继续修杜比。目前试验模块 fixo_dolby_lenovo_trial v0.1 仍安装；官方 daxService 已授予 INTERACT_ACROSS_USERS_FULL，服务可运行；DAP 注册且开关可改变 enabled，参数可读回。但开关/模式及临时 GEQ -6dB 均听不出变化，不能判定音效处理已生效。GEQ 测试已恢复原零增益。v0.2 仅本地构建，未安装。HFP 自动桥接未修改。
