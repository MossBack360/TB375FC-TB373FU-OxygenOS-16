# Marvels AI 亮度：回调到显示链路 mock，2026-12-06

用户明确要求模拟检查调用链。本轮没有替换 APK/JAR/内核，没有重启或更改通话模块。

## 结果

回调后的亮度修正链已实机验证可用，不能据此宣称 native 模型训练或真实预测质量已验证。

通过临时 Frida Java 探针调用原厂 ORBrightnessMarvelsApi.adjustBrightnessCallback，未直接改亮度值、未伪造训练样本，也未修改用户资格。getMarvelsBrightness 的临时 Hook 仅记录并返回原方法结果。

调用链：

ORBrightnessMarvelsApi.adjustBrightnessCallback(type,value)
→ MarvelsHandler，消息 5469
→ marvelsBrightnessChange
→ 更新预测偏移并 updateBrightness
→ OplusFeatureMarvelsBrightness.postProcessing
→ getMarvelsBrightness / 风险限幅
→ DPC 更新并由采集器报告新的亮度级别。

| 阶段 | 模拟偏移 | 系统报告 nit（不是光度计实测） | 系统报告亮度级别 |
|---|---:|---:|---:|
| 原状态 | NaN，未干预 | 115.8432 | 6211 |
| 正向回调 | +0.05 | 123.0312 | 6493 |
| 负向回调 | -0.05 | 115.0323 | 6171 |
| 原厂撤销回调后 | NaN，未干预 | 115.8432 | 6211 |

原厂默认曲线在当时约 185 lux 对应约 118.97 nit，感知偏移以指数公式转换。真实 DPC 调用记录输入为 115.8432 nit，输出为 123.0316 nit；主动计算对照输入约 118.9653 nit，两者不是同一个调用。总计 43 次观察包含探针的 4 次主动对照，不应把全部次数都当成系统自身触发。

## 场景限制

Settings 前台第一次未生效，回调已经进 Handler，但 isAccessibleOneSideScene=false，预测值仍 NaN。OplusAppSwitchListener 按 HOME/DEFAULT 活动查桌面包，Settings 的 FallbackHome 也在这个包级名单中。原实现明确排除桌面场景。未更改这个判断或强制资格。

改为 org.fossify.musicplayer 前台后 accessible=true，同一组回调立即生效。测试结束恢复原“显示与亮度”页面。

## 清理

原厂 reason=5467 撤销偏移，并再次恢复进入探针前的 offset=NaN、active=false、logging=false；临时方法 Hook 已撤销、注入器已退出、设备端临时脚本已删除。最终 screen_brightness_mode=1，brightness_drag_point=null。system_server PID1316、SystemUI PID2352 前后未变。

common XML SHA256 132ebe5bb8d272af0eb51e4695c8dde8d99ad02eb90bbae400cf129b7f32ff63 与 default XML c9e7bd9e6057fcf3ff5dbcc77b494f3dc7bb2c1594455308f19eb6fd32d51062 均未被 mock 修改。当前 live common XML 仍只是此前获授权加上的 MarvelsAIBrightnessSupport=1。

## v9

本轮 mock 通过后，将同一单行特性开关合入独立 v9 候选树和 staged-overrides；manifest 记录回调 mock 通过、真实预测质量未验证。删除新增那一行后文件 SHA 恢复原始 212961e3f8fce264681f275683971d1e34df43eff58258fb16626c77e60df275，证明基础配置内容被保留。v8 文件保持原样，没有编译镜像。训练、日常效果、最低亮度个性化 type=1 分支未在本轮验收。

## 电话语音为何走媒体

蓝牙传输依然是 HFP/SCO 电话语音，不是改成 A2DP 媒体传输。当前修复从 Lenovo BTCVSD 收取 mSBC、使用原厂解码得到 PCM，在 NORMAL 模式下以 AudioTrack USAGE_MEDIA 播放；麦克风以 AudioRecord MIC 采集、原厂 mSBC 编码并写回 BTCVSD。

此前实测 MODE_IN_CALL 时通话/闹钟/通知/媒体测试音都听不到，NORMAL 后本地提示音可闻。说明当前 OOS 与 Lenovo HAL 的电话模式路由未接通；不能扩大为 MTK 固件或内核完全不支持电话语音，已有双向 BTCVSD 成功验证。本轮没有对独立通话音量或原生电话流做新的适配。
