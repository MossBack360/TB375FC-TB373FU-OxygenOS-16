Lenovo TB375FC / TB373FU — OxygenOS 16 v9 完整测试包

刷机入口
1. 完整解压本包，运行 tool/SPFlashToolV6.exe。
2. Download-XML 选择 image/flash.xml；如要求认证文件，选择 image/da.auth。
3. 使用 Download Only。默认已选择 27 个 A 槽分区，包含 super、boot、vendor_boot、init_boot 和原包对应固件。
4. preloader、userdata、lenovocust、lenovoraw、efuse 默认均未选中。不要使用 Format All 或 Firmware Upgrade。

分区与内核
- super 物理大小仍为 9 GiB，只重新分配其内部逻辑分区；未改 GPT、preloader 或硬件分区边界。
- 除 super 外，正常刷入的镜像沿用 v8 完整返回包，未替换内核、未升级 init_boot 中的 Magisk。
- optional-kernel 内的 ZIP 仍是另行安装的可选内核，不参与默认烧录。

v9 主要合并内容
- 国际 ROW 地区、账号和天气配置，关于本机 OxygenOS 卡片。
- 通信共享静态配置、iPhone 入口与方向兼容、短信联系人匹配入口。
- 全屏音量背景圆角、后台卡片圆角、五指缩放清晰预览修复。
- 最新关机充电首次灭屏修复及无数字素材、ZRAM 写回脚本更新。
- 流体云胶囊高度；AI 亮度模型支持开关，原适配亮度曲线保持不变。
- 保留 v8 已有的 Settings 框架兼容、CPU/机型、底角浮窗、Homebar、USB 网络共享等基础修复。

另行安装的历史模块
optional-fixes 内的模块没有默认启用：
- HFP v0.2 旧桥接与先前蓝牙兼容 APK：保留此前方案；本轮失败的 mode 2/3、音量试验未并入镜像。
  旧桥接依赖 Root、Vector 和相应作用域。它仍有重连、延迟、耳机等限制，不代表所有普通/视频通话已修好。
- 充电保护 v0.8：尚未转为原生 init 服务，仍按原方式用 Magisk 安装。
- 快充显示 LSPosed APK：只负责识别/显示适配，不增加硬件充电功率。
Vector 仅作为这些可选 APK 的依赖随包保留，不需要时不用安装。
短信、后台圆角、马赛克和全屏音量圆角已有 v9 内置候选，不要再叠加它们的旧替换模块。

刷前与验证
- 停用旧的 Settings/SystemUI/Launcher 替换、旧圆角和旧马赛克模块，避免覆盖本包文件。
- 默认不清除用户数据，用户自定义名称和设置也会保留。首次启动后应核对 Settings、桌面、短信与关机充电。
- verify_package.py 可在电脑上只读校验文件哈希和烧录选择；SHA256SUMS.txt 保存校验值。
- 本包已做离线镜像/策略/结构检查，但尚未在设备上启动验证；它是测试包，不标为稳定发布版。
- 修改过的系统 APK 使用本 ROM 的系统分区扫描方式，不作为普通 APK 单独安装。
