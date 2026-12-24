# NX300 LUT Kit

为 Samsung NX300 原厂 1.45 增加机内 3D LUT、S2 实时取景预览和全屏 LUT 面板。相机从 SD 卡启动，主要服务在 RAM 中运行。

本项目是基于 [YeJianbo/nx300m-mod](https://github.com/YeJianbo/nx300m-mod) 和 [zui6/nx300-lut-port](https://github.com/zui6/nx300-lut-port) 的 NX300 适配/二次开发，不是上游作者或 Samsung 的官方项目。

- [安装与使用](#安装与使用) · [添加自己的 LUT](#导入自己的-lut)
- [LUT 转换工具](d4lut-tool/README.md) · [卡上说明](README-LUT.txt)
- [来源与上游关系](ATTRIBUTION.md) · [第三方许可](THIRD_PARTY.md) · [源码对应关系](SOURCE.md)

> 本发布包**不包含 PLADY 或任何第三方 LUT**。只保留作者默认风格；用户自行把 `.cube` 放进 `LUT-IN`。

## 相机端功能

- **机内 LUT**。通过 SD 卡启动，加载 NX300 的 LUT engine 和 loader；渲染 JPEG 和取景预览，SRW 传感器数据保持原样。
- **全屏 LUT 面板**。短按背面 Delete/Custom 打开；选择、切换、关闭 LUT，关闭后重新 apply 不需要重启。
- **S2 取景预览**。应用 LUT 后取景同步更新。
- **开机恢复**。记住上次选择；替换导入后首次需要重新选一次。
- **作者默认风格**。暖阳、清蓝、柔彩、冷夜、硬调黑白，以及内部 `nx300-adjust-base` 会始终保留。

## 当前限制

- 悬浮 HUD 的“左右选中即预览”尚未实现；当前使用已验证的全屏 LUT 面板。
- 最新源码版 NXUI 在 NX300 上会崩溃，本包固定使用已验证原版 `nxui.arm`（508,740 B）。
- 只支持 3D `.cube`；RAW/V-Log LUT 不适合直接用于机内 JPEG。
- 不包含 NX300M 的完整 MOD 模块、手机 App 或外部服务。

## 安装与使用

1. 卡格式化为 FAT32；
2. 把本包内容放到卡根；
3. 相机关机，卡插相机，开机；
4. 等约 30 秒；
5. 短按 Delete/Custom 打开 LUT 面板，长按是 MOD 菜单；
6. 首次没有当前 LUT，选择一项并按 OK。

> 仅改 SD 卡，不写相机固件。重要拍摄前请备份照片并试拍。

## 导入自己的 LUT

1. 卡插电脑，确认实际盘符（可能是 E/F/G）；
2. 把 3D `.cube` 放进 `LUT-IN`；
3. 双击卡根 `run-lut-import.bat`；
4. 工具自动识别盘符并写入 `nx300m-mod/looks` 和 `looks.txt`；
   它优先使用自带的 `NyLutTool.exe`，**不需要电脑安装 Python**；
5. 安全弹出卡，插相机，关机再开机。

每次导入是替换模式：只保留 `LUT-IN` 当前内容，作者默认风格强制保留；旧收藏、旧选择会清掉；不生成 `looks.old` / `state.old` / `looks.txt.bak`。

转换工具支持单个文件和文件夹批量导入，说明见 [d4lut-tool/README.md](d4lut-tool/README.md)。

## 目录

| 目录/文件 | 内容 |
| --- | --- |
| `autoexec.sh` | SD 卡启动入口 |
| `nx300m-mod/` | 相机界面、LUT engine、loader、S2 预览、默认风格和运行脚本 |
| `d4lut-tool/` | `.cube → table.d4lut` 转换器、批量导入和 GUI |
| `LUT-IN/` | 用户 LUT 来源目录（发布包为空） |
| `run-lut-import.bat` | 卡上批量导入入口 |
| `README-LUT.txt` | 卡上简短说明 |
| `ATTRIBUTION.md` | 上游来源和本项目改动 |
| `THIRD_PARTY.md` | 第三方组件与许可 |
| `SOURCE.md` | 二进制/源码对应关系 |
| `LICENSE` | AGPL-3.0 |

## 来源与许可

- NX300M MOD / NXUI / LUT engine：  
  [YeJianbo/nx300m-mod](https://github.com/YeJianbo/nx300m-mod)（AGPL-3.0）
- NX300 LUT loader 移植：  
  [zui6/nx300-lut-port](https://github.com/zui6/nx300-lut-port)
- Metol / NXUI 上游：  
  [WApaperplane/metol](https://github.com/WApaperplane/metol) · [WApaperplane/NX500-metol](https://github.com/WApaperplane/NX500-metol)

Samsung 固件、SDK、工厂 LUT、第三方 LUT 及个人照片不包含在本包中。

[源码对应关系](SOURCE.md) · [第三方许可](THIRD_PARTY.md) · [上游来源](ATTRIBUTION.md) · [AGPL-3.0](LICENSE)
