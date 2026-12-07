# v9 工作目录合并 — 2026-12-07

用户明确不再需要前面版本，要求 ROM 主目录只整理一份。

主目录 `temp3/OxygenOS_16.0.5_TB373FU_TB375FC_v2` 现在只保留 `v9-build`。保留的完整 ROM 是 `full-package-2026-12-07-stock-initboot` 及对应 ZIP，内容未改；BUILD_RESULT.json 已切换为此原版 init_boot 版本。

## 已完成

- v7 的全部11个构建工具/库实际复制到 `v9-build/tools-native`，逐文件哈希与旧工具一致。mkfs.erofs --version、shell语法检查、Python编译检查通过。
- v3 的 vendor_a、system_dlkm_a、vendor_dlkm_a、odm_dlkm_a 镜像硬链接保存在 `v9-build/base-inputs`；移动前确认samefile。旧路径移走或删除不会损失保留的硬链接文件，底层输入必须视为只读，修改使用copy-on-write。
- assemble/build_images/validate_super 使用tools-native和base-inputs。完整包准备/终结脚本改为以当前 stock-initboot 完整目录为参考，staging元数据读取v9自身，不再依赖旧Windows v3/v7/v8目录。
- 原始根层image/tool移至 `v9-build/original-v2-reference`，不因整理误删唯一原包资料。
- 当前 stock-initboot 包90文件quick验证通过；不重复读9GiB super内容，其载荷未修改。完整ZIP未重新压缩。

## 移出的旧内容

位于 `E:/OxygenOS_legacy_archives/ROM-before-v9-20261207`：

- v3、v7-build、v8-build、trash。
- v9-obsolete：旧Magisk-initboot版完整目录、ZIP/sidecar、旧BUILD_RESULT、旧tools链接。
- v9-intermediates：稀疏super、未完成慢速输出及其日志。

这些是同卷移动，未压缩、未删除，不宣称已释放空间。自动审批拒绝了最初工具链接删除/替换命令，仅返回blocked by policy；因此采用保留式迁移。管理员可用归档父目录的 `Delete-ROM-before-v9-20261207.ps1` 删除上述唯一旧工作区目录；此脚本未由agent执行，不涉及其他C-temp归档。

WSL持久v9树 `/home/gy/fixo-rom/v9-stage-20261206` 保持原样，C temp/v9-solidification-20261206仍是重建输入。原始stage_v9脚本是历史初始克隆流程，仍不能在现有v9树上重跑。未来编译新版本必须选新输出目录和日期，脚本的非覆盖保护保持。

E:/oos165_v3和部分C-temp旧lpcheck链接可能因旧目标迁移而失效；这些不是当前输入，不要借它们猜实际树。历史报告中的旧路径保留为历史，不代表当前依赖。
