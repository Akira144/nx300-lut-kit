# 源码对应关系

本发布包包含相机端脚本、转换工具和原版/移植二进制的运行文件。对应源码来源如下。

## 本项目内包含的源码

- `d4lut-tool/d4lut_tool.py`：`.cube → D4` 转换器 + GUI；
- `d4lut-tool/batch_install.py`：批量导入/替换；
- `nx300m-mod/lut-load-marker.sh`、`lut-panel.sh`、`smartfilter-preview-s2.sh`、`mfw-panel-actions.sh` 等相机端 shell 脚本；
- `nx300m-mod/looks.txt` 与默认 `looks/` 数据（作者默认风格）。

这些文件以 AGPL-3.0 分发，源码即本仓库中的脚本。

## 二进制的上游来源

| 二进制 | 上游/来源 | 说明 |
| --- | --- | --- |
| `nx300m-mod/bin/nxui.arm` | [YeJianbo/nx300m-mod](https://github.com/YeJianbo/nx300m-mod) | NX300M NXUI 原版二进制；本包固定使用已验证的 508,740 B 版本 |
| `nx300m-mod/bin/lut_engine.arm`、`lut_engine_213.arm` | [zui6/nx300-lut-port](https://github.com/zui6/nx300-lut-port) | NX300 LUT engine / 静态 glibc 2.13 构建来源 |
| `nx300m-mod/bin/lut_live_loader.arm` | [zui6/nx300-lut-port](https://github.com/zui6/nx300-lut-port) | NX300 官方 LUT loader |
| `nx300m-mod/s2/` | [zui6/nx300-lut-port](https://github.com/zui6/nx300-lut-port) | S2 预览 loader/blob/table |
| `nx300m-mod/bin/nx-remote-controller.arm` | 上游 NX300M / NX300 项目 | 服务/远程组件，当前不作为主要功能 |
| 默认 LUT 样式 | [YeJianbo/nx300m-mod](https://github.com/YeJianbo/nx300m-mod) | 作者默认风格；不是 PLADY 或第三方付费 LUT |

## 构建环境

- 相机端静态 engine：CodeSourcery 2011.03 / glibc 2.13；
- 编译选项包含 `-D_FILE_OFFSET_BITS=64 -D_TIME_BITS=32`；
- 不能直接用 Zig 自带的新 glibc 头文件替代旧 ABI；
- 详细来源和组件许可见 [`THIRD_PARTY.md`](THIRD_PARTY.md) 与 [`ATTRIBUTION.md`](ATTRIBUTION.md)。

## Samsung 内容

本包不包含：

- Samsung 固件、SDK；
- 工厂标定数据；
- Adobe/第三方相机配置；
- PLADY 或任何第三方 LUT。

## 再分发说明

如果你继续分发本包的二进制，请同时保留：

1. 本仓库的脚本和工具源码；
2. 上游项目链接与许可证；
3. 对二进制来源的说明。

上游源码与版本：

- https://github.com/YeJianbo/nx300m-mod
- https://github.com/zui6/nx300-lut-port
- https://github.com/WApaperplane/metol
- https://github.com/WApaperplane/NX500-metol
