# HFP 续修提示词：先打通 mode 2/3 本地发声

继续 TB375FC OxygenOS 蓝牙 HFP Client 语音适配。用户现在明确恢复这项研究，但本轮先解决标准通话模式的本地播放，再接入现有蓝牙语音桥接；不要同时修改编解码、音量同步、启停和输出路由。

实际仓库：`E:\工程\github\xiaoxin Oxygen\fixO`。
基线是用户已启动使用的 v9。设备当前模块、mode、HAL PID 必须重新读取，不能沿用旧会话状态。

先使用 `$tb375fc-oxygenos-port`，阅读：

- `reports/CURRENT_HANDOFF.md`。
- `reports/hfp-restored-btcvsd-lifecycle-2026-12-06.md`。
- `reports/hfp-reconnect-race-observation-2026-12-06.md`。
- `reports/hfp-mode2-policy-static-2026-12-06.md`。
- `reports/hfp-mode-routing-and-volume-trials-2026-12-06.md`。
- `patch/iphone-hfp-auto-bridge/`、`patch/iphone-hfp-pcm-bridge/`。

## 已解决和已经证实的事实

1. HFP/PBAP 客户端能力及蓝牙兼容 Hook 曾恢复连接。iPhone 可以把平板保持为通话音频设备；这只说明控制/建链成功，不代表语音自动接入扬声器。
2. 默认使用 MTK PCM/BTCVSD 路径。强制 HCI 的既有试验未观察到可供上层消费的 SCO 音频，不要重新假设普通 Android socket 中已有语音。
3. Lenovo HAL 收到 `hfp_enable`、`hfp_set_sampling_rate`、`hfp_volume`，旧实测为未实现返回；纯 `BT_SCO=on` 参数转换没有启动有效语音。
4. 手动建立完整 BTCVSD 流生命周期后，内核 IRQ、有效包与原厂 mSBC 解码输出都已验证。无需换整个内核或 HAL 才能取得语音。
5. 成功桥接是 BTCVSD → 原厂 mSBC 解码 → 16kHz 单声道 PCM → 平板本地 Unix socket → AudioTrack 扬声器；麦克风反方向采集/编码/发送也经用户确认清楚。不是由欧加互联 APK 解密整段通话音频，也不是 CallUI 自己提供语音流。
6. 旧 v0.2 自动桥接曾获用户双向通话确认，但它使用全局 MODE_NORMAL=0 与 MEDIA AudioTrack，是有局限的 workaround。重连竞态、音量、耳机选择和并行 VoIP 都未完全解决。
7. v9 完整包中的旧 HFP 桥接/兼容 APK 是可选组件，并非已原生固化的标准模式语音方案。

## mode 试验：不要把一次成功写成稳定修复

- mode 0 = NORMAL；旧受控通话中，mode 2 下多个测试流都无声，切到 0 后本地测试音可以听到。后期即使回到 0 普通电话仍曾无声，说明还有连接/流状态问题，不能认定 mode 是唯一原因。
- mode 2 = IN_CALL；v0.5 曾保持 framework/AudioPolicy 为 2，仅在 Lenovo HAL 将 2 转为 0，用户听到过语音。但那次复用了暖连接和手动 hfp_enable；精确恢复同一 ZIP 后未重现成功。它不证明 HAL 原生 mode 2 已修好。
- mode 3 = IN_COMMUNICATION；历史通话测试也有无声，但从 2 直接切到 3 可能保留 vendor 电话策略状态。不能推广成所有干净 mode 3 会话都不能工作，更不能说平板微信/Discord 普通 VoIP 坏了。
- v0.6 使用 VOICE_COMMUNICATION 后曾有声、显示通话音量，但调节无效/不连续。之后多个 gain/启停试验无声，不能把它们视为已验证版本。

## 可用的 native 线索

旧确切 HAL `audio.primary.mediatek.so` SHA256：
`a6d238b89d70d7695f5908e32c404aee3e02378544fab5affb8481ff80d3fa91`。

只有文件 SHA 匹配时才可使用下列旧偏移；否则重新定位符号/反汇编：

- `AudioALSAHardware::setMode(int)`：0x2437a0。
- `AudioALSAStreamManager::updateAudioModePolicy`：0x304510。
- `AudioALSAStreamManager::setMode`：0x2f3300。
- 已确认 `mPhoneCallControllerStatusPolicy` 对 mode 2/4 写 1、mode 0 写 0，mode 3 保留此前值。这是厂商电话策略状态，不是已经证明的单一“静音开关”。
- setMode 同时包含 suspend 和 resume；仅看到 suspend 不能证明它导致永久静音。应追踪实际分支、流恢复、call controller/SmartPA 和 AudioPolicy 路由。

## 第一阶段：不用蓝牙语音，先让标准模式下的本地测试音稳定可听

1. 只读记录当前模块及日志，找出所有 mode Hook/Frida monitor；保留回退包。不要叠加旧全局 mode0 强制与新实验，否则测试没有意义。
2. 写一个最小可重复测试工具，使用合适的受控系统入口申请模式和播放权限；确认模式实际生效，不能只看 setMode 返回或 UI owner 字段。
3. 分别测干净启动的 mode0、mode2、mode3。对 mode3 区分干净0→3与2→3；切换间正确释放流和模式 owner，恢复原状态。
4. 先使用固定的合成测试音，固定用途/采样率/增益，每轮只改一个因素。以扬声器为第一个目标，先不处理耳机和 iPhone 音量。
5. 记录实际 AudioPolicy mode、AudioFlinger track/thread/output、目标设备、音量/静音/音频焦点、HAL mode 与 vendor policy、suspend/resume 和最终路由。区分 framework mode、HAL mode、usage/content type、stream type；它们不是同一个东西。
6. 比较“mode0 可听、2/3 不可听”的精确差异。使用 REA/反汇编或短时动态探针追踪，不盲删所有 suspend，不默认换整个 HAL，也不全局将所有通话永久改0。
7. 将“framework 保持2/HAL仅对HFP转换0”保留为独立对照，而不是称为原生2。若必须靠它，明确最终哪一层仍为0以及对其他通话的影响。
8. 成功必须由用户听到测试音，并在退出后重新申请的冷启动中重复成功；PCM 非零、AudioTrack.write 成功、设备显示 speaker 都不能替代听感验证。

## 第二阶段：第一阶段重复通过后，才接入已有桥接

- 编解码/PCM 参数先保持原成功实现，只换已验证的播放适配。不要同时引入软件音量、新 usage 和新生命周期。
- 启停要考虑旧 session 清理期间收到新 ON、采样率晚到、codec 未 ready、旧 PCM 占用和连接 epoch。旧记录已经存在这些竞态，不要重复当成全新的 mode 故障。
- 先测普通电话，再测 iPhone Discord/视频通话；每项分别核对下行、麦克风、延迟、挂断恢复、重新连接。不是每项都要重新开始研究蓝牙传输。
- 最后再处理通话音量、iPhone 同步、扬声器/有线/蓝牙耳机选择和独立/并行 VoIP。不要在基础声音未稳定前把这些一起改。
- 运行时探针必须精确匹配 HAL 版本，动态找 PID，单实例，有退出/恢复。不要只恢复 ZIP 就宣称 mixer/PCM/mode/路由等运行态也恢复了。
- 不保存或上传通话音频；诊断先用合成音，语音阶段只记录必要的状态和统计。
- 只产出可回滚实验补丁，不改 v9 基线树、不自动刷 ROM。记录每轮唯一改动、实际状态、用户结果和回退方式，明确仍无法确认的环节。

第一阶段目标：得到可以反复执行的“申请 mode2 或干净 mode3 → 扬声器测试音可听 → 停止并恢复”的最小方案，或明确定位其失败的具体 HAL/AudioPolicy 分支，然后再讨论接入语音。
