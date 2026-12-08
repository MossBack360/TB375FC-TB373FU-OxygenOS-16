# 省电模式点击顺序修复 v0.1（离线候选）

用户正在刷机，本轮没有连接或操作平板，没有ADB、安装、重启或数据改写。
没有修改v10工作树，也没有生成/覆盖ROM包。

原始逻辑保留：第一次在满足条件时显示暗色联动提示，记录提示已显示；
用户选择的power_save_auto_darkmode_switch继续控制以后自动切暗色。
退出省电时原有主题恢复、高性能和均衡分支不改。

修复普通点击与首次提示后的两条路径：先请求PowerManager开启省电，
检查返回值；成功后更新选中状态，再按原偏好切暗色。失败时按真实省电/
高性能状态刷新，不切主题、不伪选中。原有充电时拒绝省电的系统策略不改。
首次提示后原有50毫秒主题回调也保留，但只在省电请求成功后调度。

## 产物与适用范围

- fixo-battery-saver-click-v0.1-test.zip：可回滚Magisk后启动测试包。
- Battery-original.apk：本地原版备份，SHA256记录在BUILD_RESULT.json。
- Battery-power-save-click-v0.1-test.apk：只供上述后启动挂载试验使用。
- module ID：fixo_battery_saver_click。
- v10离线Battery.apk与原版备份哈希完全相同。
- 测试包检查原版完整SHA256，不匹配则跳过；不与未知Battery替换包强行叠加。
- 修改后APK保留原签名块作为ROM元数据，并非新有效签名；不能普通安装，
  不能直接用于开机扫描固化。应先通过实机试验，再处理原生固化方案。

回滚：禁用fixo_battery_saver_click并正常重启，恢复ROM原版APK。
原包和原始APK均保留。当前没有在平板上安装，无需现在执行回滚。

## 离线验证

精确源SHA、DEX大小/SHA1/Adler32、ZIP CRC/条目集合/正斜杠、4字节及16KiB
对齐均通过。原APK只有classes2.dex内容变化。逐类规范化反汇编比对2775类，
除目标类外2774类可执行内容不变；只将“省略静态零值”和“显式静态零值”
视为等价。目标类原方法仅m()和onClick(View)变化，新增共享请求检查方法；
其余原方法（包括提示和偏好保存）逐段相同。JADX回读与预期顺序一致。

## 刷机完成后的待测项

1. 未充电、浅色首次开启：提示和用户选项仍在，一次请求后省电与选中同步。
2. 退出再开启：遵循原暗色偏好，不再只变主题而留在均衡。
3. 原本深色、暗色联动关闭等组合：不强制改变用户偏好。
4. 系统拒绝请求（例如充电）：主题不变，选中状态与实际一致。
5. 均衡/高性能与退出主题恢复回归。

## 复现

复制prepare.py、patch.py、package_trial.py和SingleDexPatch.java到新实验目录，
放入哈希匹配的Battery-original.apk，依次运行三个Python脚本。
工具依赖现有repo/tools/apktool_3.0.3.jar和Windows zipalign；脚本默认实际E盘仓库。
不将APK/DEX、反编译文件或生成ZIP提交Git。不要复用旧目录覆盖确认产物。
