# 智慧充电后端只读核对，2026-12-06

结论：存在真实上层控制器，但目前不能认定延迟充满/暂停充电功能可用；OPlus 充电控制与 Lenovo 驱动节点不匹配的嫌疑较强。未进行暂停/恢复充电的写入试验，不能把本次判断当作已验证的全链路失效。

实时：smart_charge_protection_switch_state=1；smart_charge_protection_status=0；charge_protection_current_state=0；regular_charge_protection_switch_state=0。另一个 smart_charge_switch_state=0 属于独立 SmartChargeController，不应据此说智慧充电保护关闭。电池 99%，USB 充电，status=2。

com.oplus.battery/.OplusBatteryService 和 vendor.oplus.hardware.charger.ICharger/default 均运行。OPlus charger 进程域 hal_allocator_default，程序 /vendor/odm/bin/hw/vendor.oplus.hardware.charger-V6-service，SHA256 f18a7a6f42cb1c018bf690d4c2a428088234e363d06b91d76c883584f2b2fb73。

现有 Battery-v7 反编译：o7.j (SmartChargeProtectionController) 使用 DeepThinker getPerformanceForLongCharging、睡眠/长期充电判定；handleStopCharging -> j5.g.E2 -> j5.b.E(5,"4++...") -> OplusBatteryManager.setChgConfig。说明并非纯 UI。当前 APK 与历史反编译本轮未重新做 hash 一致性比对，此链按现有代码记录。

当前 HAL 程序包含 /sys/class/oplus_chg/common/chg_up_limit、/sys/class/oplus_chg/battery/mmi_charging_enable、/sys/class/oplus_chg/battery/slow_chg_en 等接口；本机 /sys/class/oplus_chg 整目录不存在，也无 /sys/class/oplus_mutual。HAL 当前反复报告打开 common/plc 失败 ENOENT；此日志证明该接口不兼容，不能单独证明 setChgConfig 的每一分支都失败。Lenovo 节点 recharge_setting 存在，读值 0；protection_setting_eu 存在但当前 su 域读取 EACCES，尚未证实语义或控制能力。

下一步若修：核对当前 APK 对应方法，精确追踪 setChgConfig flag=5 到实际写节点，再核对 Lenovo 原厂可暂停/恢复充电入口，做短时可恢复试验。不能只改 UI 状态或声称 AI 算法运行即代表充电受控。当前不列为 v9 已验证修复。全程未修改设备配置。

## 后续接口可行性核对

找到真实 Lenovo 控制节点 /sys/class/wt-battery/charging_enabled，当前读值 1；input_suspend 当前为 0。两者均为 root:root 0644，SELinux 标签 sysfs_batteryinfo。没有读 stopcharging_test / startcharging_test，避免未知读取副作用。

原厂 /vendor/bin/hw/vendor.lenovo.hardware.battery-service 已提取，只读 SHA256 bd0bf4f3074edecd2b20973cd6ba53ede1d1e56cd574ecc2d91595624f6a7d23，字符串同时包含上述两个节点、set Battery Charge disabled status、set Battery protected、Max Battery Charging Level、Battery Recharging Percentage、protection_setting_eu/recharge_setting。证明原厂 HAL 至少包含对应适配路径；尚不能据此确认每个方法的精确参数、节点成功写入或与预测算法联动。

因此无需优先改内核，预计先做用户态停充/恢复接口转换，难度低至中；完整智慧作息学习仍需独立验证。建议精确定位 OPlus flag=5 的停充请求，将其映射到 Lenovo 停充接口，保留原有充电器温控与电池保护，不直接全局接管 thermal。未写任何节点、未改变充电状态。

REA 当前 Windows native provider 无法分析该 ARM64 ELF（Ghidra provider 限制，其他 provider 未配置）；本轮未安装/修改逆向环境，因此 native 具体函数反编译尚未完成，以上为运行态节点证据和静态字符串推断。


## 2026-12-06 charge protection interface and Marvels activation

Owner explicitly resumed both investigations. New fixo_charge_protection_bridge v0.8-test is installed and boot-start verified; original Battery controller fixed-90% test at 99% set regular status=1 and event bridge disabled Lenovo charging_enabled; disabling original option restored status=0/node=1 and subsequently Charging/~431mA. Worker-exit test confirmed supervisor restores an owned stop and restarts the worker. Uses settings_system.xml FileObserver events, not timed polling; native init/SELinux migration remains pending. All temporary protection state/options restored; smart switch remains its original 1, regular switch 0. ZIP SHA256 4371a293d24d833880c250b9427db3fbed27c4c2bfe697f332c833ca2dfd0453.

fixo_ai_brightness_trial v0.1 is re-enabled with user authorization. Two boots confirmed libAIBrightness.so in system_server maps, Marvels handler/collector and OEM reference files. Static default curve file unchanged; common XML differs only by MarvelsAIBrightnessSupport=1. Initial native processing timeout observed; meaningful prediction quality unverified. No fabricated training data, qualification or manual brightness adjustment. brightness_drag_point remains null. Do not label fully validated or silently disable based on the earlier pause, which this new request superseded. Archives temp4/充电保护和AI亮度-2026-12-06; v9 pending-native/charging-protection-and-ai-brightness holds candidate files, not active native integration. iPhone card static files are already staged, HFP native migration still pending. See reports/smart-charge-interface-and-ai-brightness-2026-12-06.md.
