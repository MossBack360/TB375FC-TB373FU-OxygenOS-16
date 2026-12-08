# v10 海外显示名称

用户要求将国行显示名改成对应海外系列名称。联想官方PSREF列名为 **Idea Tab Pro**：https://psref.lenovo.com/Product/Idea_Tab_Pro 。官方支持页面的海外硬件型号为TB373FU：https://pcsupport.lenovo.com/us/en/products/tablets/m-series-tablets/lenovo-idea-tab-pro-tb373fu/document-userguide 。本次仅采用海外商品名，不将用户TB375FC伪装成另一硬件型号。

v10树 `system_a/system_a/my_manifest/build.prop` 的 `ro.product.model`、`ro.vendor.oplus.market.name` 从 `Lenovo Xiaoxin Pad Pro 12.7` 改为 `Lenovo Idea Tab Pro`（19字符）。仅替换这两处显示字符串，不改 `ro.product.name`/Build.PRODUCT、device、board或功能判断。

使用原子替换，不影响硬链接克隆的v9。源码为 `patch/v10-device-name.py`，明细 `v10-build/device-name-manifest.json`，改后文件已同步staged-overrides。

复验iPhone门仍关闭、短信helper已撤回，其余12075个文件与v9保持相同身份；未改Settings APK，未操作平板，未编译镜像。没有写入或强制覆盖data里的global device_name；用户已自定义的名称仍保留。已有系统不清data刷入时，旧缓存设备名称可能需用户自行在设置更名。
