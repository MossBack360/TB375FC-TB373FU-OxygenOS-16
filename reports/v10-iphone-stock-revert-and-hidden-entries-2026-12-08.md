# v10 撤回 iPhone 专项适配及隐藏入口复查

## 后续状态：通讯修复当前不需要（2026-12-08）

用户后续明确取消通讯录及共享通讯一系列修复，要求此前窗口相关方案暂时标记为过时。v9 PBAP 同步／去重／删除标记清理、HFP 和短信联系人等修复候选不再继续测试、固化或随包分发；保留历史记录，不自动恢复。本条只更新工作范围，未操作平板、清理用户数据或再次修改本报告所述 v10 工作树，也不额外撤回已有 Android/OPlus 通信共享实现。下文仍是已完成的离线撤回记录。

用户正在刷机，明确禁止操作平板。本轮没有ADB、重启、安装或数据读写；仅离线文件分析和新工作树修改，没有编译镜像。

## 范围和原版依据

只撤回iPhone专项改动，保留Android/OPlus通信共享、Mobile network、Remote Control等此前修复。不是把整个电话框架退回一个不同版本的GLO包，也不清除联系人/短信数据。

保存的原始GLO参考：
`C:/Users/GY/Documents/GitHub/globalColorOs/work/OxygenOS_GLO/filesystems/my_region/my_region/etc/extension/com.oplus.oplus-feature.xml`。
它明确包含：

```xml
<unavailable-oplus-feature name="oplus.software.radio.hfp_comm_shared_support"/>
```

这是本地这个GLO构建的证据，不应推广为所有OxygenOS国际机型/版本均没有iPhone功能。国际版OPSynergy的APK本身确实包含iPhone页面和调用链。

入口链：`MetaDataScanner.filterCommunicationSharingActivity` → `p3.b.m()` → `p3.b.l()` → 上述feature。功能不支持时扫描器会过滤 `ACTIVITY_NAME_IPHONE_LINK`。`IPhoneLinkHelper.isSupport` 同时检查 `p3.b.m()` 与系统用户；其搜索索引加入也检查支持情况。无需给Settings/OPSynergy改签名或硬改UI可见性。

## 已落入独立v10树

WSL：`/home/gy/fixo-rom/v10-stage-20261208`。
Windows元数据、改动文件副本、打包排除策略：ROM主目录 `v10-build/`。

基于v9硬链接克隆，所有写入采用临时文件/原子替换，删除只针对v10的新目录项。v9保持不变。

1. 恢复 `oplus-telephony-common.jar` 的iPhone短信反查补丁前同版本基线，SHA256 `853d5741aff3b73579728e730dd205fe5923c9c58e3598adc3cb12da5c1f8f70`。`SmsSender` 调用及辅助类均不再存在；Android虚拟RIL兼容修复仍保留。
2. 从my_product移除新增的HFP/iPhone支持feature，在my_region按原GLO明确加入unavailable条目；其他feature不改。
3. 移除后来加入的 `bluetooth.profile.hfp.hf.enabled=true`、`bluetooth.profile.pbap.iphone=0`，回到参考GLO未定义的默认状态。没有关闭普通HFP AG/PBAP server，不全局禁用正常蓝牙耳机。
4. 移除仅为iPhone页面提供的 `fixo-iphone-orientation.rc`，并同步删打包元数据条目。
5. 记录 `PACKAGING_POLICY.json`：后续v10完整包不得再夹带旧HFP PCM模块、iPhone蓝牙兼容APK、短信联系人Hook，不能把pending-native/hfp误并入。Vector若仍供其他可选功能使用，不因此一并删掉。

共5个文件变化/移除。XML、ZIP检查通过；feature enabled条目0处、unavailable条目1处，短信helper不存在；启动脚本未见重新强开HFP/iPhone的命令。其余12076个现有文件与v9保持相同硬链接身份。不是实机验证。

## 联系人、拨号和音频究竟改在哪里

- PBAP清理/去重、蓝牙HFP支持条件、mode试验主要在 `patch/iphone-hfp-audio-hook` 外置Hook；原生Bluetooth JAR试验仍在v9 pending区域，未进活动树。
- 当前树的 `oplus_bluetooth_common_ext.jar` SHA256为 `df8321c652380ceee3a8bed45aa076281a4ae4b16b4d37763c2d15e30bb58ddd`，与未打试验补丁的快照逐字节哈希相同。因此不替换它来“回退一个并不存在的修改”。
- HFP PCM/音频mode桥接也是外置可选模块，没有固化到v9系统HAL；不能说这次重新改好了HAL。v10不再分发/启用该模块。
- v9的GoogleDialer、Messages、ContactsProvider、TeleService前端本轮没有修改APK。与iPhone相关的自定义拨号策略在Hook/能力门等外围；保留Android通信共享需要的现有前端，不用不同GLO版本APK盲目整包覆盖。
- 若保留data刷机，旧Magisk/LSPosed模块、联系人缓存和历史短信可能仍存在；本轮没有操作平板去停用它们，也不会通过ROM脚本自动清用户数据。后续实测前需单独确认旧iPhone模块未生效。

## 设备互联隐藏入口重新盘点

依据当前OPSynergy反编译 `com.oplus.linker.entrance.scan.helper`：

| 入口 | 已确认条件 | 本轮处理 |
|---|---|---|
| iPhone互联 | 上述feature、OplusTelephony能力、系统用户 | 恢复GLO禁用门 |
| Remote Control | 官方包 `com.oplus.remotecontrol` 的RemoteControlActivity存在且enabled | 保留现有修复，不改 |
| Link to Windows | 此构建 `LinkToWindowsHelper.isSupport()`直接return false | 不硬开启 |
| Android Auto | Gearhead中的IA设置Intent能resolve | 不凭空制造组件 |
| NFC入口 | EntranceUtils.isNfcSupport | 不伪造硬件能力 |
| Touch Pay | NFC adapter存在且声明android.hardware.nfc | 不强开 |
| OWork | 扫描 `com.oplus.owork.ui.main.guide.GuideActivity` 的入口元数据 | 确认为另一条件入口，不能说只有Remote Control |
| 碰一碰/TouchInteractions | 扫描 `com.oplus.pantaconnect.nfc.ui.NfcSettingsActivity` 元数据 | 还要核对实际组件/硬件，未强开 |
| 个人热点 | 此Helper虽读取用户限制信息，但最终直接return true | 不再把日志中的限制值误当最终隐藏条件 |

还存在统一过滤层：`StaticVisibilityParser` 读取 `wireless.static.visible.key`，组合原生/OPlus/app feature与用户类型；`ApiLevelParser` 检查Android、OPlus OS及出厂API范围；`UriVisibilityParser` 可向目标Provider查询运行态可见性；`ConfigXmlParser` 还读取入口配置覆盖。因此“没有机型黑名单”不等于“没有被隐藏功能”。

本次覆盖设备互联的10个helper及统一扫描/可见性解析链，并不等于已经穷尽Settings全APK所有页面。对其他页面应按具体controller/metadata继续追踪，不再给全局“没有其他隐藏功能”的保证。

## 交接

代码在 `patch/v10-stock-iphone/`。stage脚本只能对新目录执行一次，不能覆盖现有v10。
v10-build包含 `iphone-revert-manifest.json`、`validation.json`、`staged-overrides`、`filesystems`、`PACKAGING_POLICY.json`。尚未准备完整包、编译super或刷机。后续其他bug应继续改v10树，打包前落实排除策略，不重新调用v9的iPhone/SMS注入阶段。
