# NX300 LUT Kit v1.0.0

## 内容

- NX300 全屏 LUT 面板与 LUT engine；
- 5 个作者默认风格 + 内部 `nx300-adjust-base`；
- 空的 `LUT-IN`，用户自行放入 3D `.cube`；
- `d4lut-tool`：`.cube → table.d4lut`，支持单个和文件夹批量导入；
- `run-lut-import.bat`：自动识别卡盘符；
- 默认项保留、替换模式、不生成旧备份；
- 完整 README / THIRD_PARTY / ATTRIBUTION / SOURCE。

## 特性

- 全屏 LUT 可用；
- 选 LUT、关闭 LUT、重新 apply 不需要重启；
- JPEG 照片 LUT；
- S2 实时取景 LUT；
- 开机恢复上次选择；
- 不包含 PLADY 或任何第三方 LUT。

## 已知限制

- 悬浮 HUD 的“左右选中即预览”未完成；
- 最新源码版 nxui 在 NX300 上不稳定，本包固定使用已验证原版 `nxui.arm`；
- 不包含完整 NX300M MOD 模块、手机 App 或外部服务；
- 仅支持 3D `.cube`；RAW/V-Log LUT 不适合直接用于机内 JPEG。

## 来源

基于：

- https://github.com/YeJianbo/nx300m-mod
- https://github.com/zui6/nx300-lut-port
- https://github.com/WApaperplane/NX500-metol

详见仓库 `ATTRIBUTION.md`、`THIRD_PARTY.md`、`SOURCE.md`。
