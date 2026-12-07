# 给下一位 agent 的修复与 ROM 编译提示词

以下内容可直接作为新对话任务。先补上本轮 bug 清单。

---

继续 Lenovo TB375FC/TB373FU 的 OxygenOS 16 移植工程。

实际仓库：`E:\工程\github\xiaoxin Oxygen\fixO`。
`C:\Users\GY\Documents\GitHub\fixO` 不是当前仓库，是旧的非 Git 残留。

先使用 `$tb375fc-oxygenos-port`，阅读：

1. `reports/CURRENT_HANDOFF.md` 最后的最新记录。
2. `reports/v9-full-build-2026-12-07.md`。
3. `reports/settings-rom-signature-audit-2026-11-12.md`。
4. `patch/v9-solidification/` 下的构建、验证脚本。

用户已确认 v9 基本可用；这不等于每项功能都完成回归。以已交付的 v9 为基线，保留其完整包、源码和解包树，不覆盖。不要自动恢复已暂停的 Dolby/HFP 研究。

本轮要修的问题：

- 【在这里列出 bug、触发步骤及预期行为】

可以由子 agent 分别只读调查独立问题，主 agent 统一修改 APK/JAR 和合并；不要让多个 agent 同时改同一份产物。先用可回滚补丁验证，再固化到新树，最后打新版本完整包。

## 一、APK 签名：必须按本工程实际方案处理

### 官方原版 APK

- 未修改内容的官方 APK 直接保留原签名，不要统一重新签名。
- 替换前核对 packageName、versionCode、sharedUserId、签名身份、权限和目标分区。
- 检查 `/data/app` 是否有更新副本覆盖系统分区版本，不要仅凭文件已写入就宣布生效。

### 修改系统 APK：Settings、SystemUI、Launcher 等

- 修改已签名内容会破坏其原签名的内容校验；zipalign 不会修复签名。
- **保留原签名块不等于生成有效签名**，也不是拥有 OPlus 私钥。
- 本 ROM 曾实机验证：修改过的 Settings 保留对应原 APK 的 v3 签名块，以系统分区路径在开机包扫描前出现，可以被本 ROM 接受，UID/签名身份保持。证据见签名审计报告。
- 这是本 ROM 的特定系统包扫描行为，不能推广为所有 Android、所有 APK 均适用。不能用“adb install 成功”代替开机系统扫描测试。
- 优先沿用当前 v9 的实际 APK 基线和签名处理；不要拿旧 v5.3 payload 整包覆盖最新 APK，更不要盲目导入另一版本 APK 的签名块。
- DEX 最小替换参考 `patch/v9-solidification/repack_dex.py`；旧专用方案参考 `patch/reuse_settings_signing_block.py`、`patch/package_settings_rom_scan_trial.py`。先读代码和输入 SHA 约束再复用。
- 非目标 ZIP 条目必须保持，精确断言只改变计划中的 DEX/资源；检查 DEX magic、长度、SHA-1、Adler32、ZIP CRC 和路径。
- 按本工程标准做 4 字节 ZIP 对齐，含原生库时检查 16 KiB 对齐；若插回签名块，最终 APK 再做一次对齐检查。
- `apksigner verify` 的 content-digest mismatch 必须如实记录。它不因保留 signer metadata 就变成“签名校验通过”；开机扫描接受、shared UID、启动和功能回归要另行确认。
- 不要默认修改全局 PackageManager、关闭全局签名校验，或把系统 shared UID 应用随便改用新的 debug/platform key。这些都不是本工程现有方案。
- 修改 Settings 时先确认问题究竟来自 APK 还是缺失的 OPlus framework 方法。v9 基线保留原版 Settings，并在框架侧做兼容；不要自动恢复旧的所有 Settings smali 改动。

### Magisk 补丁中的 APK

- **Magisk ZIP 不会自动给内部 APK 签名，也不会自动绕过 PackageManager。**
- 系统替换 APK 优先使用已验证的“开机扫描前覆盖正确系统路径”方案。旧 Settings 测试结构是 `system/system_ext/priv-app/Settings/Settings.apk`；其他 APK 应按其真实安装路径放置，不能照抄 Settings 的目录。
- 不要把开机后脚本 bind 进程看到的 APK，当成固化开机扫描也一定成功。后置替换可能依赖已有包记录，不能用它证明固化可用。
- 模块安装后检查 ZIP 入口没有反斜杠，目标文件确实挂载；重启后读取 mounted SHA、`pm path`、`dumpsys package`、进程和 logcat，确认没有包解析、证书、shared UID 或权限错误。
- 一个 APK 只能有一个有效替换来源；停用冲突模块，用同一 module ID 升级或合成一个新模块，避免挂载互相覆盖。
- 自己编写的独立 LSPosed/辅助 APK 是另一类：正常用自己的稳定密钥签名，后续升级继续用同一密钥。密钥保存在安全本地位置，不提交 Git；不要将其冒充原厂系统签名。
- RRO 也是独立 APK，仍需满足目标 ROM 的 overlay 规则和启用条件，不能因为放入模块就认为自动生效。

## 二、固化与完整 ROM 构建

ROM 主目录：
`E:\工程\github\xiaoxin Oxygen\temp3\OxygenOS_16.0.5_TB373FU_TB375FC_v2`

已交付基线：
`v9-build/full-package-2026-12-07`

持久 WSL 树：
`/home/gy/fixo-rom/v9-stage-20261206`

- 对新版本建立独立树/输出目录，绝不重跑初始 staging 去覆盖 v9。若用硬链接克隆，所有改动采用“写临时文件再原子替换”，避免原地修改破坏基线。
- 配置/prop/特性表直接合并到对应分区；保留其他无关条目。动态功能按已有 init/服务/SELinux 方案集成，不能只把 Magisk 的 service.sh 复制进去就宣称固化成功。
- v9 的 HFP 旧桥接、部分蓝牙兼容、充电保护、快充显示仍有随包可选组件；未完成原生迁移的项目如实列明，不把本轮失败试验默默并入。
- 沿用 `prepare_build.py`、`build_images.sh`、`assemble_super.sh`、`validate_super.py`、`prepare_full_package.py`、`finalize_full_package.py`、`verify_full_package.py` 的流程，但它们含 v9 的固定路径和日期，必须为新版本调整，不能直接覆盖执行。
- WSL alias `/tmp/...` 可能在重启后消失；核对实际持久路径、工具和原始 vendor 输入，不凭旧 alias 猜目录。
- EROFS 的 fs_config、SELinux file_contexts、新 init 文件和 split-policy digest 必须同步。用实际 vendor 策略合并检查，并说明是否使用 `-N`；编译通过不等于实际权限已验证。
- libsparse 在 Windows 挂载盘的小块 I/O 很慢：输入复制到 WSL ext4，在本地组装 super，再大块复制结果回 E 盘。不要将慢误认成卡死反复开构建。
- 保持物理 super 为 9,663,676,416 字节，main_a/main_b 上限 9,661,579,264；若不足，先报告实际布局，不能擅自改 GPT/preloader。
- 默认保留 v9 已验证基线的 vendor/DLKM、boot、vendor_boot、init_boot 等非目标镜像；不默认换内核、不格式化 userdata、不改 preloader。
- 完整包按基线携带工具、全部默认选中的固件及 `image/flash.xml`，Download Only；原布局的 27 个 A 槽选择需要再次核对。preloader、userdata、lenovocust、lenovoraw、efuse 保持未选。
- 打包工具不要携带指向旧包的 history.ini。生成各文件哈希、manifest、刷机说明和回退说明。

## 三、必须完成的验证与交付

1. 三个新 EROFS 镜像完整读回检查。
2. LP 布局/容量/槽位检查；重新解出七个活动逻辑分区，逐个与输入 SHA-256 比对。
3. 修改的 APK/JAR 做目标条目差分、DEX、CRC、签名身份处理和最终对齐检查。
4. 新完整 ZIP 拒绝反斜杠入口，进行完整 CRC 检查，保存 ZIP/super SHA-256。
5. 用独立补丁测试过的功能，固化后仍应再做启动和对应功能回归；既有 Magisk 测试通过不代表镜像启动一定通过。
6. 构建授权不等于自动刷机授权。未刷机时标注“离线检查通过，固化后的实机验证待做”。
7. 更新 CURRENT_HANDOFF、对应报告和补丁目录，明确已验证/未验证、原生/可选组件。Git 只保存源码、脚本和记录，不提交固件、APK、镜像、私钥或原始私人日志。

最终给用户完整包和已解压目录的绝对路径，说明默认烧录范围、可选模块、剩余问题及回退方法，不把“完成打包”写成“所有功能验证通过”。

## 2026-12-07 v9 workspace consolidated
ROM root now holds only v9-build plus README. Active stock-initboot package/ZIP unchanged. Actual tools in v9-build/tools-native, original vendor/DLKM hardlinks in base-inputs, root image/tool moved into v9-build/original-v2-reference. Current scripts no longer require Windows v3/v7/v8 directories. Old versions, obsolete Magisk-initboot package and sparse intermediates moved to E:/OxygenOS_legacy_archives/ROM-before-v9-20261207; not deleted or compressed. Automatic review blocked initial old-link deletion; manual admin delete script provided in archive parent, not executed. See reports/rom-v9-workspace-consolidation-2026-12-07.md. Persistent WSL and C temp/v9-solidification inputs still required; historical stage_v9 cannot be rerun over current tree.
