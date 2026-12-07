# C 盘 temp 根层清理 — 2026-12-07

用户明确要求去掉最外层不需要的文件。仅处理 `C:/Users/GY/Documents/GitHub/temp` 的直接文件，没有递归处理子目录。

93 个文件已移入 Windows 回收站，合计451.8 MiB，失败0。包括旧 UI PNG/JPG 截图/逐帧图片，以及4份可重新导出的 dexdump/资源文本。不是永久删除，清空回收站前可恢复；不宣称已释放磁盘空间。

保留全部目录、APK/JAR/ZIP、原生库、镜像、工具、源码/脚本、运行日志、录屏、Perfetto trace、HTML复现页、XML/WEBP素材和签名密钥 `cts-test-key.jks`。当前 v9 构建输入和 HFP 研究资料未移除。

逐项绝对路径、字节数、SHA256和操作结果位于本地 `out/storage-audit-20261207/c-temp-root-recycled-20261207.json`。日志只记录文件元信息，没有读取或输出私钥。

这条记录取代此前“所有清理都仅盘点、没有删除”的当前状态；此前盘点发生时该表述仍正确。其他旧版本归档任务尚未执行，不要误认为已上传或已从原目录移除。

## 后续：49个根层旧文件归档
2026-12-07 用户要求先归档完全可归档的根层资料。49个旧PiP/手势测试文件与早期AI脚本，原始907064362字节，归档为 E:/OxygenOS_legacy_archives/C-temp-root-files-20261207/C-temp-root-legacy-files-2026-12-07.zip，707577829字节，SHA256 d0830c6099a175dff1511ee49ed4a5082f780ef4ee5277f48c5d076776fe24d5。
完整ZIP CRC和条目检查通过；包内ARCHIVE_MANIFEST.json保留原文件名、大小、时间。原49文件随后从根层移入Windows回收站，非永久删除。temp/README-归档索引.md已写入恢复位置。APK/JAR/SO、密钥、当前v9/HFP和子目录未触及。
这与此前72个旧目录归档是两项独立操作；72目录的管理员手动删除状态未在本轮确认。
