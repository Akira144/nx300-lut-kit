# 来源与关联项目

本项目是 **NX300 的独立移植/二次开发**，不是 Samsung 官方项目，也没有得到上游作者或 Samsung 的官方背书。

## 直接基础

| 项目 | 作者 | 用途 | 许可 |
| --- | --- | --- | --- |
| [YeJianbo/nx300m-mod](https://github.com/YeJianbo/nx300m-mod) | YeJianbo | NX300M 的机内 LUT、NXUI、S2 预览、LUT 面板、loader/marker 约定、服务脚本 | AGPL-3.0 |
| [zui6/nx300-lut-port](https://github.com/zui6/nx300-lut-port) | zui6 | NX300 的官方 LUT loader、NX300 engine、S2 方案、stock 头生成 | 见上游仓库 |
| [WApaperplane/NX500-metol](https://github.com/WApaperplane/NX500-metol) | WApaperplane | Metol / NXUI 上游，nuklear 头参考 | AGPL-3.0（按上游声明） |
| [WApaperplane/metol](https://github.com/WApaperplane/metol) | WApaperplane | Metol 原始上游 | AGPL-3.0 |
| [zui6/nx300-remote](https://github.com/zui6/nx300-remote) | zui6 | NX300 JPEG 取景 daemon 参考（当前未集成手机 App） | MIT |

## 本项目的改动

- 将 NX300M 的 LUT 机制适配到 NX300 1.45；
- NX300 静态 glibc 2.13 engine 与 loader marker 流程；
- 全屏 LUT 下关闭/重新 apply 不卸载 hook；
- `--replace` 批量导入工具，保留作者默认风格；
- `.cube → .d4lut` 转换工具（改编自上游 `tools/cube_to_d4.py`）。

## 与上游的关系

- 本项目**不是 GitHub Fork**，因为 NX300 与 NX300M 的固件地址、build tag、ABI 和模块布局不同；
- 发布说明中保留上游链接、作者名和许可证；
- 不把上游的完整 NX300M MOD 冒充为本项目成果；
- 不包含 Samsung 固件、SDK、工厂标定或第三方付费 LUT；
- **不包含 PLADY LUT**。

## 不包含的内容

- Samsung 相机固件、SDK、工厂标定；
- Adobe/第三方相机配置；
- PLADY 或任何第三方 LUT；
- 个人照片、设备转储、密钥。

## 许可

相机端脚本与移植代码按 **AGPL-3.0** 分发；第三方组件按各自许可。完整许可和组件列表见：

- [`LICENSE`](LICENSE)
- [`THIRD_PARTY.md`](THIRD_PARTY.md)
- [`SOURCE.md`](SOURCE.md)

与本项目相关的上游作者、贡献者和用户，请保留他们的署名与仓库链接。
