# 第三方来源与许可

本项目是 NX300 的非官方移植，包含/参考了多个上游项目。各组件的版权与许可归原作者所有；本项目不重新授权这些组件。

## 相机端

| 组件 | 来源 | 许可 / 说明 |
| --- | --- | --- |
| NX300M MOD、NXUI、LUT engine、S2 预览 | [YeJianbo/nx300m-mod](https://github.com/YeJianbo/nx300m-mod) | AGPL-3.0；本项目的主要参考 |
| NX300 LUT loader / stock 头 / S2 方案 | [zui6/nx300-lut-port](https://github.com/zui6/nx300-lut-port) | 许可见该仓库；NX300 官方 loader 47,388 B 与 blob 方案 |
| Metol / NXUI 上游 | [WApaperplane/metol](https://github.com/WApaperplane/metol) | AGPL-3.0 |
| NX500 Metol / nuklear 头 | [WApaperplane/NX500-metol](https://github.com/WApaperplane/NX500-metol) | 仓库声明 AGPL-3.0；`test_server/nxui/vendor/` |
| Nuklear | [Immediate-Mode-UI/Nuklear](https://github.com/Immediate-Mode-UI/Nuklear) | MIT / zlib；见 `NUKLEAR-LICENSE` |
| jsmn | [zserge/jsmn](https://github.com/zserge/jsmn) | MIT |
| NX300 remote daemon / Android App | [zui6/nx300-remote](https://github.com/zui6/nx300-remote) | MIT；当前未集成 |

## 手机 / 桌面客户端

以下组件在 NX300M 上游中存在，本项目当前未打包；若集成，需遵守对应许可：

| 组件 | 来源 | 许可 |
| --- | --- | --- |
| NXConnect | [Katsiy/NXConnectForNX500](https://github.com/Katsiy/NXConnectForNX500) | AGPL-3.0-or-later |
| CXO FilmPack | [Macchen666816/CXO-FilmPack](https://github.com/Macchen666816/CXO-FilmPack) | 非商业许可 |
| SESL 图标 | [tribalfs/sesl-androidx](https://github.com/tribalfs/sesl-androidx) | Apache-2.0 |
| Gradle Wrapper | [Gradle](https://github.com/gradle/gradle) | Apache-2.0 |
| PySide6 / Qt | [PySide6](https://pypi.org/project/PySide6/)、[Qt](https://www.qt.io/) | LGPL-3.0-only |
| LUT Previewer | [hestela/lut-previewer](https://github.com/hestela/lut-previewer) | MIT |
| CUBE to XMP | [OwenWhw/CUBE-to-XMP](https://github.com/OwenWhw/CUBE-to-XMP) | MIT |

## 不包含的内容

本项目**不包含**：

- Samsung 相机固件、SDK、工厂标定；
- Adobe 或第三方相机配置文件；
- 由这些数据导出的风格表；
- 个人照片、设备转储、密钥、本机配置。

这些内容请从各自授权来源获取。

## 参考图片

NX300M 上游 LUT 面板的参考样图来自 NASA、danielbuechele 和 SpaceX；风景图 CC BY 2.0，人像与发射照片为公共领域。裁剪/缩放说明见上游 `mod/metol/assets/README.md`。

## 免责声明

本项目与 Samsung Electronics 无关联。Samsung、NX300 是其各自权利人的商标。

相机 MOD 有卡顿、写入失败、需要重启的风险。使用前请备份照片；重要拍摄前先试拍。
