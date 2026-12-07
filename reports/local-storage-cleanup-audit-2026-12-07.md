# 本地工程清理盘点 — 2026-12-07

本次没有删除、移动或改写任何被盘点文件；只生成盘点清单。未连接或操作平板。

不要整删 C:\Users\GY\Documents\GitHub\temp。它不是纯缓存，混有解包 ROM、补丁源码、原始证据与 v9 重建输入。

大小是逻辑文件长度之和，不等于实际可释放空间；目录链接未跟随，硬链接/稀疏文件可能导致重复计数。

C 盘 temp 合计约 57.59 GiB；E 盘 fixO/work 约 80.64 GiB。

## 必须保留

- 原始 ROM、镜像归档、解包 ROM 树，包括 globalColorOs/work、E 盘 temp3 的两个 ROM 目录，以及 WSL 的 v8/v9 解包树。
- C temp/work/coloros-tb375-system、systemext、vendor、product、odm 是解包分区，不是反编译；全部保留。
- E fixO/work/zui-17.5-super、各 opd2514-*-images*、opd2514-a30-my_product 等也属于镜像/解包参考，按用户要求保留。不能仅因 v2/v3 后缀认定重复。
- E fixO/.git、patch、scripts、hall、hall-v2、reports、skills；稳定安装、temp4 的正式补丁归档及 v8/v9 完整包。
- C temp/v9-solidification-20261206：当前 native_helpers.py、repack_dex.py、stage_v9.py 明确读取它，暂不能删除。
- C temp/tools：v9 校验明确依赖其中 aosp15_partition_tools；另有 APK/EROFS 工具。
- C temp/fastcharge-hook-mini：是 Gradle 源码工程，不是反编译。
- C temp/hfp-auto-build、hfp-source-20261206、module-backup-2026-12-06-before-coloros：历史成功桥接、研究源码和回退依赖，先保留。
- 其他带 app/src、build.gradle、gradlew 的独立工程先保留源码；其中 .gradle、build、app/build 通常可重建，不代表整个工程可删。

## 当前常用反编译：暂留

- C temp/SystemUI-live-current-code：SystemUI smali 基线。
- C temp/settings-v7-dexpatch、settings-v7-res：当前一轮 Settings 代码和资源工作副本。
- C temp/oplus-framework-live-code、oplus-framework-v7-decoded、oplus-framework-res-decoded。
- C temp/Bluetooth-current-jadx、VirtualCommService-current-jadx、oplus-telephony-common-sms-jadx。
- C temp/OPSynergy-current-jadx：先保留这一份，其他 Synergy 副本待下方比对结果。
- C temp/WirelessSettings-v7-src、Battery-v7-src、Battery-v7-res：仍涉及通信共享/电池页面。
- E fixO/work 中尚在使用的原厂 OOS/ColorOS 对照暂不批量清空；本次未核实每份输入 APK 的版本及独有修改。

## 第一批旧反编译/旧构建候选

这些不是原始或解包 ROM。它们大多属于旧 Settings/失败的手柄试验/验证产物。删除前应保留最终补丁包及独有修改源码；本清单没有把“可重新生成”当成“字节完全重复”。

合计约 9.42 GiB；绝对路径另存 cleanup-candidates.csv。

| 路径 | 逻辑大小 GiB |
|---|---|
| `C:\Users\GY\Documents\GitHub\temp\apk-src-aipaint` | 0.066 |
| `C:\Users\GY\Documents\GitHub\temp\apk-src-custcore` | 0.021 |
| `C:\Users\GY\Documents\GitHub\temp\apkmeta-aipaint` | 0.020 |
| `C:\Users\GY\Documents\GitHub\temp\apkmeta-custcore` | 0.001 |
| `C:\Users\GY\Documents\GitHub\temp\apkmeta-mindpilot` | 0.022 |
| `C:\Users\GY\Documents\GitHub\temp\cpu-name-fix-v03-decompiled` | 0.006 |
| `C:\Users\GY\Documents\GitHub\temp\jar-compare-v06` | 0.024 |
| `C:\Users\GY\Documents\GitHub\temp\jar-compare-v11` | 0.024 |
| `C:\Users\GY\Documents\GitHub\temp\verify-v06` | 0.024 |
| `C:\Users\GY\Documents\GitHub\temp\verify-v10` | 0.024 |
| `C:\Users\GY\Documents\GitHub\temp\verify-v10-final` | 0.024 |
| `C:\Users\GY\Documents\GitHub\temp\settings-ai-entry-work` | 0.888 |
| `C:\Users\GY\Documents\GitHub\temp\settings-v7-resdecode` | 0.295 |
| `C:\Users\GY\Documents\GitHub\temp\fixo_corners_v02_stage` | 0.000 |
| `C:\Users\GY\Documents\GitHub\temp\fixo_corners_v03_stage` | 0.000 |
| `C:\Users\GY\Documents\GitHub\temp\fixo_corners_v04_stage` | 0.000 |
| `C:\Users\GY\Documents\GitHub\temp\fixo_market_name_v0.1` | 0.000 |
| `C:\Users\GY\Documents\GitHub\temp\fixo_market_name_v0.2` | 0.000 |
| `C:\Users\GY\Documents\GitHub\temp\freeform-indicator-alpha-zero-v13-build` | 0.227 |
| `C:\Users\GY\Documents\GitHub\temp\freeform-indicator-instant-hide-v11-build` | 0.227 |
| `C:\Users\GY\Documents\GitHub\temp\freeform-multiscale-hide-both-handles-v14-build` | 0.227 |
| `C:\Users\GY\Documents\GitHub\temp\freeform-fourfinger-native-corner-v10-build` | 0.227 |
| `C:\Users\GY\Documents\GitHub\temp\__pycache__` | 0.000 |

### C temp/work 中的旧 Settings 阶段

| 路径 | 逻辑大小 GiB |
|---|---|
| `C:\Users\GY\Documents\GitHub\temp\work\decode-settings-payload` | 1.059 |
| `C:\Users\GY\Documents\GitHub\temp\work\decode-settings-v39-stock` | 0.760 |
| `C:\Users\GY\Documents\GitHub\temp\work\verify-settings-v4` | 0.758 |
| `C:\Users\GY\Documents\GitHub\temp\work\v3-signature-check` | 0.406 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v5.2-confirmed-ui-release-handler` | 0.364 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v5.1-release-handler-and-performance` | 0.364 |
| `C:\Users\GY\Documents\GitHub\temp\work\recover-settings-v39` | 0.364 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v52-module` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v5.0-volume-and-performance-selinux` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v4.9-volume-and-performance-shell` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v4.7-fixed-performance-bridge` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v4.8-volume-sample-and-performance` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v4.6-fixed-performance-bridge` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v4.4-viper-top-level` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v4.3-postscan` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v4.5-viper-top-level-clean` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\v45-archive-check` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\Settings-v4-build` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\Settings-v4.4-build` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\Settings-v4.2-build` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\Settings-v4.5-build` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\Settings-v5.1-restore-volume-preview-build` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\Settings-v4.8-build` | 0.182 |
| `C:\Users\GY\Documents\GitHub\temp\work\settings-v52-dex` | 0.087 |

## 日志与记录：应留在哪里

- 正式说明和修复结论：E:\工程\github\xiaoxin Oxygen\fixO\reports（尤其 CURRENT_HANDOFF.md）。
- 本地原始证据：C temp/reports、C temp/out、C temp/pip-investigation-*、各 hfp-*、region-account-weather-*、charger-* 实验目录中的日志和 README。out 混有原始记录、源码及模块，不能一口气删。
- C temp 根目录的 *.md、hfp-*.txt、iphone-*.txt/log、pbap-test-log.txt、settings-crash-audit*.txt、settings-smoke-v7.json、pip_surface_*.txt、pip_window_*.txt 应先归档。
- .perfetto-trace、图层 trace、录屏是诊断证据；可压缩冷藏，不是当前编译依赖，但删除后无法从 APK 还原。
- framework-cts-dexdump.txt、freeform-*-dexdump.txt、settings-resources-*.txt 属于工具输出，可由原 APK 重生成；与实际运行的 logcat/dumpsys 区分。
- 像素截图、逐帧 PNG、重复录屏可在保留关键样本和报告后清理。不要因为文件夹叫 reports 就认为里面只有文字，它也含 APK。

## 链接：不是额外的 ROM 副本

- `C:\Users\GY\Documents\GitHub\temp\color_super_link` → `\\?\E:\工程\github\xiaoxin Oxygen\temp3\TB375FC_ColorOS16.0.7\image`
- `C:\Users\GY\Documents\GitHub\temp\lpcheck` → `\\?\E:\工程\github\xiaoxin Oxygen\temp3\OxygenOS_16.0.5_TB373FU_TB375FC_v2\v5-build\package\image`
- `C:\Users\GY\Documents\GitHub\temp\lpcheck_v6` → `\\?\E:\工程\github\xiaoxin Oxygen\temp3\OxygenOS_16.0.5_TB373FU_TB375FC_v2\v6-build\package\image`
- `C:\Users\GY\Documents\GitHub\temp\lpcheck_v7` → `\\?\E:\工程\github\xiaoxin Oxygen\temp3\OxygenOS_16.0.5_TB373FU_TB375FC_v2\v7-build\package\image`
- `C:\Users\GY\Documents\GitHub\temp\lpout_v6` → `\\?\E:\工程\github\xiaoxin Oxygen\temp3\OxygenOS_16.0.5_TB373FU_TB375FC_v2\v6-build\verify`
- `C:\Users\GY\Documents\GitHub\temp\lpout_v7` → `\\?\E:\工程\github\xiaoxin Oxygen\temp3\OxygenOS_16.0.5_TB373FU_TB375FC_v2\v7-build\verify`
- `C:\Users\GY\Documents\GitHub\temp\origlp` → `\\?\C:\Users\GY\Documents\MEGA下载\OxygenOS_16.0.5_TB373FU_TB375FC_v2\image`
- `C:\Users\GY\Documents\GitHub\temp\origout` → `\\?\E:\工程\github\xiaoxin Oxygen\temp3\OxygenOS_16.0.5_TB373FU_TB375FC_v2\v6-build\verify\original_super`

不要对这些链接使用递归删除工具。若只整理入口，应只删除链接本身并验证目标未被跟随。

## 本次没有作出的结论

- 没有证明所有名字相近的反编译逐字节相同。
- 没有将整个 temp/out、work、fixO/work、fixO/extract 判为垃圾。
- 没有建议删除签名密钥、唯一源码、确认过的补丁归档、ROM 原包/解包树。
- v9 尚未首次开机验证，v8 回退包及构建基础仍应保留。

完整大小明细位于 fixO/out/storage-audit-20261207/*.json；这是审阅清单，不是自动删除脚本。

## E 盘第二批：旧反编译参考，先复核独有修改再清理

下列目录来自九月旧轮次。它们优先级较低，但尚未逐一确认没有独有 smali 修改，因此不并入上面的直接候选总数。

| 路径 | 逻辑大小 GiB |
|---|---|
| `E:\工程\github\xiaoxin Oxygen\fixO\work\decoded` | 3.157 |
| `E:\工程\github\xiaoxin Oxygen\fixO\work\lift-to-wake-trial-2026-09-10` | 2.045 |
| `E:\工程\github\xiaoxin Oxygen\fixO\work\oxygen-launcher-current-2026-09-10` | 1.366 |
| `E:\工程\github\xiaoxin Oxygen\fixO\work\oxygen-ui-current-2026-09-09` | 1.320 |
| `E:\工程\github\xiaoxin Oxygen\fixO\work\icons-verify` | 0.217 |
| `E:\工程\github\xiaoxin Oxygen\fixO\work\global-polish-verify` | 0.217 |

## OPSynergy 多份反编译的核对
5 个目录各有 12,392 个文件，但总字节数不同，已经不能认定为逐字节重复。可能含反编译器格式/生成名称差异，也可能是代码版本差异。完整逐小文件哈希耗时较长，本次浅盘点已停止该项，不据此自动删除。先保留 OPSynergy-current-jadx；其他四份可在保留原 APK 后作为第二批复核：opsyn-decomp-20261205、OPSynergy-src-20261205、OPSynergy-v7-jadx、OPSynergy-v7-src。

## 追加：更早的遗留目录与 C 盘 fixO

### C:\Users\GY\Documents\GitHub\fixO
这不是当前工程、不是链接，也没有 .git；目前只剩 out 和 work。
- out/solidify-confirmed-fixes-2026-09-10/erofs_system_ext 和 erofs_test_product 是早期 EROFS 打包试验残留；E 盘当前工程还留有对应阶段的包、镜像和记录。
- work/zui-17.5-super/system_ext-files 是原厂 ROM 解包残留，按用户要求暂留。
- 三个底层分区目录都有 Windows 拒绝读取的 ACL，WSL root 同样不能读。本次没有改 ACL。盘点得到的 0 字节只是“可读取部分为零”，绝不代表目录为空或不存在唯一文件。
- 因此它不再需要作为源码工程保留，但暂不把整个 C fixO 列为可直接删除；应先确认其中解包内容在 E 盘有完整副本。

### E:\工程\github\xiaoxin Oxygen\fixOxygen\work
这是更早一轮工作目录，约 3.63 GiB，包含 settings、device-framework、device-services、framework、oplus-framework、sig-bypass、assemble、verify、verify-fw、fp-input。
settings 有 apktool.yml 和 smali_classes*，device-services 也是 smali 反编译，属于旧产物，不是完整 ROM 解包树。若不再维护早期方案，可在保留 fixOxygen/patch、fixOxygen/out、fixOxygen/extract 后清理这些 work 子目录。旧脚本若再次使用，需要重新反编译/生成对应输入；独有手工 smali 修改应先归档。

### E:\工程\github\xiaoxin Oxygen\temp
确认 26 个顶层目录具有 apktool.yml 或 JADX sources/resources 结构，属于早期反编译/工作副本。主要包括：
- zui-settings-10.057-decoded、fixo-settings-app、fixo-settings-built-decoded、memory-settings-20260912。
- oxygen-services-20260912-smali、oxygen-oplus-services-20260912-smali、oxygen-SettingsProvider-20260912-smali。
- opd2514-systemui-smali、opd2514-aimemory-*、opd2514-aipaint-*、opd2514-dmp-decoded。
- ums-current-decoded、ums-current-smali、breeno-touch-16.5.8-decoded、soundrecorder-live-16.14.18-20260913-decoded。
- 旧 wake-gesture/framework 验证目录。
这些不属于本轮 v9 活动输入，作为第二批旧方案候选；完整绝对路径在 early-decompile-candidates.csv。尚未逐一核对独有手工修改，不能将“旧”直接等同于“完全重复”。
特别不要连同 temp/opd2514-system-ext-all、opd2514-my-product-*、opd2514-my-stock-* 等 ROM 提取内容一起删。
