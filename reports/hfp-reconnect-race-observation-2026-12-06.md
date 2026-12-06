# HFP 语音恢复情况，2026-12-06

用户反馈语音突然不可用，随后在同一轮明确回复“现在又好了”。本轮设备操作仅只读，没有卸载、禁用、替换或重启任何语音组件。

确认 fixo_hfp_pcm_bridge v0.2、fixo_virtualcomm_backend v1.6、Vector 均启用；HfpAutoBridge 与 Frida 原生监听器运行。Audio HAL SHA256 保持 a6d238b89d70d7695f5908e32c404aee3e02378544fab5affb8481ff80d3fa91；HfpAutoBridge.jar SHA256 5bf10fd98c4a07ab5a7ffbad32446bdf458482969ec00ab68329090ca406392d。Vector 模块 dev.mossback360.fixo.iphonehfp 已启用，作用域 system/0 和 com.android.bluetooth/0，蓝牙 Hook 有实际命中。

最初采样没有活动通话、SCO 未接通、当前启动日志只有监听已准备；历史 native.log 是跨会话追加，不能当作本次开机新错误。随后实时出现 HFP AudioOn、hfp_enable=true、MODE=0、BRIDGE_STARTED；该会话结束时 MIC_BYTES=774240、SPEAKER_BYTES=773760，证明桥接曾实际搬运双向数据，不等同单凭数字保证听感。

另捕获生命周期风险：uptime 776528 收到 OFF，旧 Session 进入清理；778617 已收到新 ON，但直到 778680 旧 Session 才 BRIDGE_STOPPED。现有 state(2) 在 current 非空时不新建会话，而 cleanup 后清空 current，没有重放这个新 ON。这个样本可能造成快速切回 iPhone 再选平板时漏启动。尚不能据此认定用户最初失败的唯一原因；未在正常通话中贸然更改服务。后续如修，应保存 desiredAudioOn，在旧会话清理后按最新期望状态重建，并防止重复会话/失败忙循环。

当前用户已确认恢复，保持现状。原始蓝牙/Telecom/音频快照在本地 hfp-regression-20261206，含设备和通话标识，不上传 Git。
