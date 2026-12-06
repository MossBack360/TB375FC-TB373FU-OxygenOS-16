# 国际版账号入口与天气地区配置修复 — 2026-12-06

## 原问题与依据
用户在欧洲，Settings 顶部登录入口打开 com.oneplus.membership/.sdk.ui.member.MemberActivity，进入印度 Red Cable 页面，无法登录；无位置权限时桌面小时天气显示印度默认地点。
本次原机实际值为 ro.oplus.pipeline.region=IN、ro.oplus.pipeline_key=IN、ro.oem.key1=IN、ro.oplus.image.my_region.type=IN_all；此前 v0.1 地区试验模块没有安装，不能把前一天 ROW 运行态当作本次状态。

当前 Settings 逆向结果：MemberController.isPreferenceAvailable → SystemInfoUtil.supporMemberCenter → isMemberRccShow → isSupportRccShow；支持条件为 CustomizeFeatureUtils.isSupportMemberRccShow 或 isSupportOHIndiaVersion。对应配置名为 com.android.settings.app_member_rcc_show / com.android.settings.in_version。
本机 /my_region/etc/extension/com.oplus.app-features.xml 含 in_version，并指定 oneplus.in 的会员 API、网页、账号网关。保存的 OxygenOS_GLO 原厂同文件不含 in_version，三项地址使用 EU 服务。全球版配置也包含会员服务地址，所以不能声称全球版完全没有会员组件。

## 实际修改（保留所有其他特性）
模块 ID fixo_region_row_trial，v0.2-test。
静态属性恢复：
```
ro.oplus.image.my_region.type=ROW_all
ro.oplus.image.my_region.version_name=1EP0000
ro.oplus.pipeline.region=ROW
ro.oplus.pipeline_key=ROW
ro.vendor.oplus.regionmark=ROW
ro.oem.key1=ROW
```
特性文件仅合并七个键，逐项采用保存的 OxygenOS_GLO：
- 删除 com.android.settings.in_version。
- 三个 com.oneplus.membership.*url_host 恢复欧洲/国际地址。
- 添加 com.android.settings.app_member_rcc_url 的 EU 地址。
- com.oplus.tzupdate.timezone_url 恢复 weather-api-eu.allawnos.com。
- 删除国际版原文件没有的 com.oplus.weather.service.weather_host 印度服务器覆盖项，让原框架自行选择默认主机；没有凭空编造服务器。
构建脚本断言所有不在上述七键中的条目保持原值。没有覆盖整张特性表，没有替换 Settings、账号、天气或时钟 APK，也没有改语言或 persist.sys.oplus.region（当前 OC）。

## 加载、验证与结果
Magisk post-fs-data 早期只读 bind 覆盖目标文件；先校验目标原 SHA-256，不匹配则跳过文件绑定并记日志。system.prop 提供 ROW 属性。模块文件设 system_file 标签。
已实际重启，boot_completed=1；ROW/ROW/ROW 属性读回正确，挂载文件 SHA-256=10fcc5764fabcf87adf92bae55fa524e4e3e09767efdd1ef907d775df49e87ad。
请求用户解锁、点设置登录、随后回到小时天气桌面；用户回复“现在已经正常了完全正常”。记录为本轮前台视觉确认，不扩大为已测试完成真实账号登录、所有天气城市或无定位的独立 A/B。
HFP 自动桥接仍 READY / MONITOR_ARMED；没有修改音频文件。

## 小组件定位
appwidget 活跃提供者是 com.oneplus.deskclock/com.coloros.widget.smallweather.OppoWeatherSingle，属于时钟 APK，不是 net.oneplus.widget。ClockWidgetWeatherService 从 OPlus Weather Provider/secure weather info 观察天气。
时钟世界城市初始化另有 h6.f0（DefaultCityConfig），读取 assets/defaultcity.properties，并按 persist.sys.oplus.region 选城市；GB=308（伦敦），OC_EXP=829（北京）。这条世界城市初始化路径本身不能直接当作本次小时天气印度城市的根因。此次一起修正了 ROM 地区身份与印度服务器覆盖；尚未逐项拆分哪个值独立决定原先的小时天气城市。

## 固化与回滚
已保留旧配置和属性快照；本次未重打 super、未写入 ROM 树。
固化时直接把上述六属性分别写入 my_manifest/my_region 的实际原始属性文件，并按七键合并 my_region/etc/extension/com.oplus.app-features.xml；无需 bind 或常驻进程。不要用整个 GLO 特性文件覆盖已有修复。
回滚：禁用 fixo_region_row_trial 后重启，恢复固件原始属性与配置；未清空账号/天气/时钟数据。
构建源码 patch/region-row-trial/build_v0_2.py；传入 --work-dir 指向含 app-features-original.xml 的外部备份目录，--global-config 指向参考 GLO XML。二进制和原厂配置保存在 temp4/international-region-account-v0.2，不入 Git。
