# v9 固化准备，2026-12-06

本轮仅准备树和代码候选，没有编译分区镜像、super 或完整刷机包，也没有刷入设备。v8 保留原样。

实际 Linux 树：`/home/gy/fixo-rom/v9-stage-20261206`；兼容入口 `/tmp/fixo-v9-stage-20261206`。
Windows 本目录 `staged-overrides/` 保存全部改动文件副本；`filesystems/` 保存打包元数据，不是完整分区内容。

## 采用最新已实测修复，不按旧表版本号选取

| 项目 | v9 当前状态 |
|---|---|
| 关于本机卡片 | 最新官方 OOS 资源叠加已写入，含横屏最后一帧 |
| 国际地区、账号、天气 | 已合并实测 ROW 属性及 app-features，保留用户语言和地区数据 |
| iPhone 横屏 | 转为针对 com.oplus.linker 的 init 开机 oneshot 兼容命令 |
| 通信共享 | 最新 telephony JAR、能力叠加、特性表及 HFP/PBAP 属性已写入；不再强制启动虚拟 RIL |
| ZRAM 写回 | 最新热状态判断和限额逻辑已转换为原生单 worker，避免服务停止自身 |
| 关机充电 | 最新首次 secondary blank 跳过补丁、无数字六帧素材、18 秒兜底及 Power 唤醒逻辑已写入；原生运行态目录和权限候选已添加 |
| 流体云胶囊 | 实测 24dp 的三个高度资源已写入静态 RRO |
| 短信联系人匹配 | 由 Hook 转为 telephony JAR 注入入口直接调用，保留姓名、昵称和号码选择规则 |
| 全屏音量圆角 | 转为 VolumeBlurManager 内部参数修复，仅改背景圆角 |
| 后台圆角 | 最新预览卡片和 live-app 动画双路径已转换为 Launcher 内实现；按显示缩放补偿，保留 weight/crop/alpha |
| 五指缩放马赛克 | 已转换为 oplus-services 中全分辨率清晰预览，原 Gaussian 路径不变，未加入失败的手柄试验 |
| iPhone 通话语音、蓝牙联系人依赖 | 完整实测模块和源码已保存在 pending-native/hfp；另有去除 Vector 的蓝牙布尔条件 JAR 候选，尚未启用或写入活动树 |

## 仍需完成的固化工作与检查

1. HFP 桥接的原生 init 服务及权限迁移。它原来借助 Magisk 的进程上下文，不能仅复制 service.sh 就宣布完成。实时只读核对确认 HAL 域为 `mtk_hal_audio`。还需迁移蓝牙两个接通条件、PBAP 刷新去重和桥接服务的可写日志路径。
2. 对新增运行态目录 SELinux 策略做合并检查；随后需要原生启动回归。充电和 ZRAM 的新原生改写尚未实机验证。
3. 修改后的 Launcher/SystemUI APK 必须核对当前 ROM 的包管理扫描方案。保留原签名块不等于重新签名成功；本轮仅通过 ZIP 内容差分、DEX 汇编及 16 KiB native-library/4-byte ZIP 对齐检查。
4. 检查所有更改与 v8 基线的差异，检查各项功能后再决定打包。

本目录有 `BUILD_NOT_READY.json`，当前不是可刷包。未引入当前失败的杜比试验或已暂停的 AI 亮度试验。

## 软件更换是否需要重新适配

短信修复落在 `OplusSmsDispatchersControllerImpl.injectSmsFromPtc(String,String)`，不是 Google 信息的私有 UI/数据库。更换短信客户端通常不需要重写匹配算法，但仍需测试默认短信角色和接收链；更换欧加电话框架、联系人来源或方法签名，需要重新核对。现有未知发送者历史短信不会自动整理，本次没有部署事后修改 Google 私有数据库的任务。

HFP 语音修复落在 Lenovo Audio HAL 的 hfp_enable、BTCVSD/mSBC PCM 与系统音频流桥接，并配合蓝牙接通条件；不是改 CallUI 发声。换拨号界面通常不需要重写 PCM 桥接，但要验证 Telecom 状态；更换 HAL、蓝牙栈或内核必须复测。桥接只接受已实测的 HAL SHA-256 a6d238b89d70d7695f5908e32c404aee3e02378544fab5affb8481ff80d3fa91。

## 记录

`staged-files.json`：修改前后 SHA-256、来源和状态。
`dex-patch-manifest.json`：逐 APK/JAR 改动的 DEX 条目；所有其他 ZIP 内容保持一致。
`integration-sources/`：本轮转换代码及脚本。
`pending-native/hfp/tested-module/`：当前实机已验证模块的完整只读快照。


## 后续：Marvels 回调 mock 已通过

2026-12-06 后续验证确认模型回调能通过原厂限幅/DPC 改变实际报告的亮度并恢复。现已将 MarvelsAIBrightnessSupport=1 的单行配置合入活动 v9 候选树，原适配配置其余字节保持一致。此条更新先前“AI 亮度暂不入树”的状态；真实训练/预测质量仍未验收，不因此解除 v9 的构建前检查。详见 reports/ai-brightness-callback-mock-2026-12-06.md。
