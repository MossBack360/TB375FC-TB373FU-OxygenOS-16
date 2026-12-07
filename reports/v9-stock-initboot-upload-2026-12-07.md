# v9 原版 init_boot 上传包 — 2026-12-07

用户要求用 `C:\Users\GY\Documents\MEGA下载\initboot oxy\init_boot.img` 重新打完整包，准备自行上传。

- 原文件 8,388,608 字节，Android boot header v4，kernel_size=0，ramdisk_size=3,094,071。
- 输入/包内 init_boot SHA256：`7138f0e13e396c57e6860b24c1f9ddb9fec77a7400347f6231ac36aab533602b`。
- 替代旧 v9 init_boot SHA256：`301b05071bde4a4ad8a214818b2df1d0d088909832cc80d3c4504e11f3ec6fea`。
- 使用用户提供文件原始字节，未加入 Magisk 修补；并非重新编译或重新打包 ramdisk。

输出在 ROM 主目录的 `v9-build`：

- `full-package-2026-12-07-stock-initboot/`
- `OxygenOS_TB375FC_v9_full_stock-initboot_2026-12-07.zip`
- ZIP 8,741,083,502 字节，SHA256 `1467825b929cee28ec26736b3ab1d94525862325a10c9dc815f47bc999e1d90f`。
- `.zip.sha256` 和 `BUILD_RESULT_stock-initboot.json` 保存机器可读结果。

没有重编译 super。其 SHA256 仍为 `09696be74c1c1bb875ba478cad0682f0113e14d38631959168cc6337e032ccea`；所有其他镜像及 scatter、工具配置、可选模块均保持原 v9 内容。新旧镜像目录的未变镜像使用硬链接；init_boot 是单独复制，未写穿旧包硬链接。原 v9 包保持原样。

90 文件清单检查通过：除 init_boot、刷机说明、新增 stock-initboot 记录外，payload 字节哈希均与原清单一致；manifest 和 SHA256SUMS 同步更新。默认 27 个 A 槽选择、Download Only、preloader 等保护分区未选保持不变。完整 ZIP CRC、路径检查及 ZIP 内 init_boot 哈希均通过。

用户已确认原 v9 基本启动可用，但此原版 init_boot 组合尚未实机验证。可选 Magisk/LSPosed 修复仍需用户自行准备 Root/框架，不会因附带于压缩包就自动启用。本轮未操作平板、未上传文件。

重打包源码：`patch/v9-solidification/repackage_stock_initboot.py`。
