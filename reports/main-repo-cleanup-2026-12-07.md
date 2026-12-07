# 主工程内部清理清单 — 2026-12-07

仅盘点 E:\工程\github\xiaoxin Oxygen\fixO。本次未删除或移动文件。

## 先保留

- .git、patch、scripts、hall、hall-v2、reports、skills、.codex、README、KNOWN_ISSUES。
- fixOxygen/patch/legacy 是已跟踪的旧修复源码，不是反编译垃圾。
- build/zui-lenovo-privacy-module/module.prop 是已跟踪文件，因此不要根据 build 名字就整个删。
- release 是正式发布归档；out 中已确认补丁、原始日志、当前研究和ROM构建输入先保留。
- work/zui-17.5-super、opd2514-*-images*、opd2514-a30-my_product 和根目录两个大 ZIP 按用户要求保留ROM原始/解包资料。两个ZIP大小不同，不能认定重复。
- tools 保留；当前脚本需要 apktool 和分区工具。

## 第一批旧反编译与验证副本

以下不属于当前 v9 构建输入。删掉不会改变已打好的ROM或patch源码；未来重跑历史脚本可能需要重新反编译。只要保留原APK及独有手工修改，就可清理工作副本。

| 相对主工程路径 | 逻辑GiB |
|---|---|
| `work/decoded` | 3.157 |
| `work/lift-to-wake-trial-2026-09-10` | 2.045 |
| `work/oxygen-launcher-current-2026-09-10` | 1.366 |
| `work/oxygen-ui-current-2026-09-09` | 1.320 |
| `work/oxygen-wallpapers-current-2026-09-10` | 0.819 |
| `work/settings-v5.3-current-decoded-2026-11-12` | 0.766 |
| `work/icons-current` | 0.217 |
| `work/icons-verify` | 0.217 |
| `work/icons-oxygen` | 0.288 |
| `work/global-polish-verify` | 0.217 |
| `work/oneplus-ai-verify` | 0.052 |
| `work/oneplus-ai-code-verify` | 0.079 |
| `work/material-stroke-render-trial` | 0.110 |
| `out/v03-decode-check` | 0.622 |
| `out/v03-decode-check2` | 0.622 |

本组共约 11.90 GiB。

## 旧 super 的重复读回检查目录

out/solidify-confirmed-fixes-2026-09-10 共约45.37 GiB，是最大占用项，但不能整目录删。
下面两项只是组包后用 lpunpack 重新解出的检查副本，保留旁边源镜像、patches、zips、PLAN.md、SHA256SUMS 即可重新生成。与用户要保留的活动ROM解包树区分：

- `out/solidify-confirmed-fixes-2026-09-10/check_confirmed_super`：8.25 GiB。
- `out/solidify-confirmed-fixes-2026-09-10/check_new_super`：7.99 GiB。

不要连同父目录的成品镜像、super_parts 原始输入、patches、zips一起删。大小是逻辑长度；硬链接和稀疏文件可能使实际释放空间更小。

## Gradle 缓存可清理

只删除清单所指的 .gradle、build、app/build；不删除 app/src、gradle wrapper、build.gradle、整个补丁源码目录。

- `patch/audio-mode0-trial/.gradle`
- `patch/audio-mode0-trial/build`
- `patch/audio-mode0-trial/app/build`
- `patch/callui-tone-trial/.gradle`
- `patch/callui-tone-trial/build`
- `patch/callui-tone-trial/app/build`
- `patch/drag-radius-hook/.gradle`
- `patch/drag-radius-hook/build`
- `patch/drag-radius-hook/app/build`
- `patch/iphone-hfp-audio-hook/.gradle`
- `patch/iphone-hfp-audio-hook/build`
- `patch/iphone-hfp-audio-hook/app/build`
- `patch/iphone-sms-contact-hook/.gradle`
- `patch/iphone-sms-contact-hook/build`
- `patch/iphone-sms-contact-hook/app/build`
- `patch/pip-native-radius-hook/.gradle`
- `patch/pip-native-radius-hook/build`
- `patch/pip-native-radius-hook/app/build`

## out 当前明确保留的项目

- about-card-oos-v0.3-2026-12-05、fluid-capsule-height-v0.2-2026-12-05。
- charger-skip-secondary-first-blank-v0.8-2026-12-06、charger-frontend-no-percent-v0.2-2026-12-06。上面四项是当前 stage_v9.py 明确读取的ZIP来源。
- hfp-audio-native-2026-12-05、mode2-hal-static-2026-12-06、hfp-mode-routing-20261206：正在恢复研究的HAL、反汇编和历史试验。
- storage-audit-20261207：本次盘点明细。
- 其他 confirmed、正式模块ZIP及运行日志，不在未核对前一口气删除。失败模块也可能是有价值的对照；可只清掉其可重建的展开副本。

## 不建议做的操作

- 不要整个清空 work、out、build、fixOxygen、release。
- 不要将 Git ignored / untracked 等同可删：当前还有未跟踪源码。
- 本轮没有对全部候选做逐字节重复证明；“可重建”与“完全重复”不同。
- 完整白名单在 out/storage-audit-20261207/main-repo-cleanup-candidates.csv，无自动删除命令。
