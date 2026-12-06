# 充电保护接口与 Marvels AI 亮度，2026-12-06

## 充电保护接口：当前模块实测通过

模块 fixo_charge_protection_bridge v0.8-test，ZIP SHA256 4371a293d24d833880c250b9427db3fbed27c4c2bfe697f332c833ca2dfd0453。已安装，重启后 supervisor 与 worker 自动启动。

只衔接 OPlus 原控制器的生效状态，不替换作息学习或原生温控算法。smart_charge_protection_switch_state 与 smart_charge_protection_status/charge_protection_current_state 共同决定智慧保护；regular_charge_protection_switch_state 与 regular_charge_protection_status 决定固定上限。桥接映射到 /sys/class/wt-battery/charging_enabled；没有修改内核、OPlus/Lenovo HAL 或 input_suspend。

通过 FileObserver 监听主用户 settings_system.xml 的原子写入事件，100ms 合并通知后用系统 settings 命令读取这几个键；没有每秒定时轮询。SettingsProvider 本身的异步持久化会带来数秒延迟。原生 app_process 不在 AMS 应用 PID 表中，直接 ContentObserver 注册和 Settings.System 读取不可用；未通过修改系统访问检查绕过，采用文件事件和合法的 settings shell 接口。

已验证：
- 99% 电量时直接短时停充，Charging -> Not charging，电流随后为 0；恢复后 Charging、电流约 431000uA。
- 临时设置智慧保护“生效状态”用于接口测试，事件桥接能停充并恢复；这不是 AI 预测效果测试。
- 重启后使用原 Battery 控制器：临时开启固定 90% 上限，原控制器自行将 regular_charge_protection_status 置 1，桥接停充；关闭后原状态回 0，桥接恢复开关，随后重新读到 Charging 与约 431mA。临时选项已经恢复为原值，智慧开关 1、固定上限开关 0、生效状态均为 0。
- worker 异常退出时 supervisor 恢复本服务持有的停充并重启 worker；记录见 worker-recovery-probe.txt。所有权标记避免启动时无条件恢复其他控制者停充。更复杂的多控制者并发尚未专门验证。

不能声称已验证原厂 AI 作息预测会在自然场景中正确触发；已验证的是它下游可执行的保护通路。用户态模块路径通过；ROM 原生 init/SELinux 迁移未完成，不算已经进入 v9 活动树。

回退：先关闭保护并确认 charging_enabled=1，再停 supervisor/worker，禁用模块并重启。模块自带 uninstall.sh，退出只恢复本服务持有的停充。保留原厂温控和电池驱动保护。

## Marvels AI 亮度：已开启并确认模型加载，效果未验证

重新启用此前由用户暂停的配置试验；用户本轮已明确授权继续。只加 MarvelsAIBrightnessSupport=1，未改 APK/JAR、模型库、资格状态、样本或标定曲线。

- 两次启动均确认 system_server 加载 /system_ext/lib64/libAIBrightness.so；ORBrightnessMarvelsHandler、采集器和前台/屏幕事件订阅已出现。
- 原厂自行生成 level_nit.txt、aibrightness.csv、bright_config.txt 和 MarvelsConfig.xml。代码从当前 IDisplayBrightnessModelExt 导出亮度级别/nit 与自动亮度区间作为参考，未人为生成训练数据。
- 默认配置 XML SHA256 c9e7bd9e6057fcf3ff5dbcc77b494f3dc7bb2c1594455308f19eb6fd32d51062 保持不变。common XML 仅增加上述单行，删除它后 SHA256 恢复原始 212961e3f8fce264681f275683971d1e34df43eff58258fb16626c77e60df275。
- brightness_drag_point 仍为 null。模型初始日志出现过一次 Process WorkThread::Process out of time，未观察到系统服务循环崩溃；没有获得足以证明预测改善亮度的结果，因此保持试验状态。

它不覆盖我们适配的静态基础曲线文件，但原厂实现可在基础曲线上产生目标 nit 修正，也能更新运行态个性化 drag spline。这类动态修正本来就是该功能的用途，不能承诺“开了也完全不改亮度行为”。新用户 AnnoyedUser=-1 按代码 !=0 可初始化；不应误说必须等 14 天才加载模型。14 天统计与后续用户资格判断有关。

回退 AI：禁用 fixo_ai_brightness_trial 并重启；原文件恢复。此时尚无新 brightness_drag_point。以后若积累了个性化曲线，需要另查是否保留用户偏好，不应直接清除用户数据。

## v9 状态

iPhone 卡片所需 HFP 特性、最新 telephony JAR、能力叠加与蓝牙配置已在 v9 树中；通话 PCM 桥接和蓝牙依赖的原生迁移仍未完成。当前两项新增试验归档在 pending-native/charging-protection-and-ai-brightness，未擅自列成稳定固化结果。没有编译新 ROM 镜像。
