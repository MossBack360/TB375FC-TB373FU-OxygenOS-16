# 省电模式首次提示及暗色联动：离线点击顺序修复

日期：2026-12-08。用户正在刷机，明确禁止操作平板。本轮没有ADB、安装、
重启或设备数据读写。只读取本地APK和WSL离线v10基线，生成独立测试产物；
没有改写v10树、镜像或原包。

## 原始逻辑与结论

入口是BatteryModePreference.onClick，不是Settings APK。
首次提示需要原有亮/暗模式、alertAutoDarkmode和真实省电状态等条件满足；
显示后用B3记录提示已出现。正向选择g3写power_save_auto_darkmode_switch，
后续h8.q.m按此偏好和当前主题执行暗色联动；q.y在退出时保留原恢复行为。
因此首次提示和以后自动暗色是原设计，不应删掉。

省电接口已经连接：j5.g.j3直接返回PowerManager.setPowerSaveModeEnabled。
确认的代码缺陷是返回值被忽略：普通入口先q.m切主题再调用j3；首次提示
后的m()先调度50毫秒暗色回调再请求省电。请求失败仍本地选中省电，随后
真实状态通知可将其改回。此前充电场景能触发此不一致，但不能因此将
整个用户现象解释为“正常设计”，也不能保证所有非充电现场原因已实机验证。

## 最小修复

只改classes2.dex中的一个类：
com.oplus.powermanager.fuelgaue.basic.customized.BatteryModePreference。

- 普通点击、提示后的入口统一调用fixoRequestPowerSave。
- j3成功才设置mode2、刷新选中，再执行/调度原有暗色联动。
- j3失败先以均衡为默认，再用原o()读取真实省电/高性能状态，刷新UI并返回。
- B()提示、首次记录、三个提示回调、暗色偏好与u()主题回调本身均不改。
- 50毫秒回调只在请求成功后调度。均衡、高性能和退出主题恢复代码不变。
- 不新增后台轮询、重试、HAL桥接或充电限制绕过。

## 基线和产物

v10离线路径：/home/gy/fixo-rom/v10-stage-20261208/system_ext_a/system_ext_a/app/Battery/Battery.apk。
其SHA256与此前留存原包完全一致：
`a4060e58a1564cb80e204c1e8a1715ef8a4ac3687b26bee1eb3795a642214e9d`。

实验目录：temp4/battery-saving-2026-12-08。
修改APK SHA256：`6831eee40418b4c084246bf26a13b215927d82d94f20c673b73801db2c070f24`。
测试ZIP SHA256：`df7011a79754d584d6bf5eeaf1fb499a75112a797ab4135db618a540546c23ed`。
模块ID：fixo_battery_saver_click，v0.1-test。仅在原APK正常扫描后精确哈希
核验并挂载；基线不匹配时跳过。保留原签名元数据不等于新有效签名，
不允许把此后启动候选直接当开机扫描已验证固化包。

## 验证与状态

2775类逐类反汇编比对通过：只目标类语义变化，另2774类可执行内容不变；
仅对静态默认零值显式/省略编码作等价归一化。目标原方法只m/onClick变更，
新增一个共享方法，其余原方法完全相同。ZIP唯classes2.dex变化，资源与
Manifest未变；DEX头/校验、ZIP CRC/条目、Windows正斜杠与APK对齐通过。
JADX回读确认成功/失败路径及提示后50毫秒行为。

当前状态：离线候选完成、未安装、未实机测试、未固化。刷机结束后再验证
首次提示、一次点击、暗色偏好、失败回退和三档回归。回滚为禁用该模块后
重启；原ROM包保持不变。通讯录/共享通讯过时状态不变。
