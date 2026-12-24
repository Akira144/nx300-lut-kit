# NX300 LUT Kit v1.0.1

修复 v1.0.0 发布包缺少运行时文件的问题，并让卡上导入不再依赖 Python。

## 修复

- 补回 `custom_tap.arm`、`common.sh`、`camera_control.sh`、`hotspot.sh`、`telnet_toggle.sh`、`preview-softstop.sh`、`logs-export.sh`；
- 补回 `busybox.arm`、`telnet_login.arm`；
- 修复 Custom 键没有接管、LUT 面板打不开的问题；
- 新增 Windows 独立导入器 `NyLutTool.exe`，不需要 Python；
- 卡上 `run-lut-import.bat` 优先调用 `NyLutTool.exe`；
- 保留作者默认风格和替换模式。

## 内容

- NX300 全屏 LUT 面板与 LUT engine；
- 作者默认风格：暖阳、清蓝、柔彩、冷夜、硬调黑白；
- 内部基准 `nx300-adjust-base`；
- 空的 `LUT-IN`，用户自行放入 3D `.cube`；
- `d4lut-tool`：`.cube → table.d4lut`，支持单个/文件夹批量导入；
- `run-lut-import.bat`：自动识别卡盘符；
- 不包含 PLADY 或任何第三方 LUT。

## 已知限制

- 悬浮 HUD 的“左右选中即预览”未完成；
- 最新源码版 NXUI 在 NX300 上不稳定，本包固定使用已验证原版 `nxui.arm`；
- 不包含完整 NX300M MOD 模块、手机 App 或外部服务；
- 只支持 3D `.cube`；RAW/V-Log LUT 不适合直接用于机内 JPEG。

## 来源

基于：

- https://github.com/YeJianbo/nx300m-mod
- https://github.com/zui6/nx300-lut-port
- https://github.com/WApaperplane/NX500-metol

详见 `ATTRIBUTION.md`、`THIRD_PARTY.md`、`SOURCE.md`。
