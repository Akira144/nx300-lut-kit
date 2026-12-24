# NX300 LUT → D4 转换工具

把常见 `.cube` 3D LUT 转成 NX300 机内菜单使用的 D4 表，并可直接安装到卡上的 `nx300m-mod` 目录。

- 输入：`.cube`（`LUT_3D_SIZE` 2–129）
- 输出：`looks/<key>/table.d4lut`
- 输出大小：**4,380 字节**
- 布局：3 个 9×9×9、10-bit 平面，每平面 730 个 uint16（729 个采样 + 1 个零填充）
- 推荐：Windows 独立程序 `NyLutTool.exe`，不需要安装 Python
- 备用：Python 3.8+ 源码版，转换只用标准库；GUI 使用 Tkinter

本工具改编自 [YeJianbo/nx300m-mod](https://github.com/YeJianbo/nx300m-mod) 的 `tools/cube_to_d4.py`，按 AGPL-3.0 分发。

---

## 快速使用（Windows，无需 Python）

Windows 双击：

```
run_gui.bat
```

卡上批量导入双击：

```
run-lut-import.bat
```

它们优先调用 `NyLutTool.exe`。只有 exe 不存在时才回退到 Python。

源码版可选：

```bat
python d4lut_tool.py --gui
```

在窗口里：

1. 选择 `.cube`；
2. 选择卡上的 `nx300m-mod` 目录；
3. 填 Key（英文小写，例如 `my-lut`）；
4. 填显示名称（例如 `My LUT`）；
5. 勾选“写入 looks.txt”；
6. 点“转换并安装”。

工具会生成：

```
nx300m-mod/looks/my-lut/table.d4lut
```

并在 `looks.txt` 末尾追加：

```
my-lut|My LUT|0|0|0|0|0|0|0
```

安装前会自动备份 `looks.txt` 为 `looks.txt.bak`。

---

## 命令行

只生成 `.d4lut`：

```bat
python d4lut_tool.py input.cube output.d4lut
```

直接安装到卡：

```bat
python d4lut_tool.py input.cube ^
  --mod-root E:\nx300m-mod ^
  --key my-lut ^
  --label "My LUT" ^
  --append-catalogue
```

参数：

| 参数 | 说明 |
|---|---|
| `--mod-root` | 卡上的 `nx300m-mod` 目录 |
| `--key` | 目录名，必须匹配 `[a-z0-9][a-z0-9_-]{0,40}` |
| `--label` | 菜单显示名称，不能包含 `|` |
| `--append-catalogue` | 写入 `looks.txt`（会先备份） |
| `--method legacy` | 三线性采样，默认，和作者旧版逐字节一致 |
| `--method round` | 最近邻采样，边缘更硬，一般不建议 |

---

## 整卡工具包（推荐，自动识别盘符）

把 `card-lut-kit` 里的内容复制到卡根：

```
X:\run-lut-import.bat
X:\d4lut-tool\
X:\LUT-IN\
X:\nx300m-mod\
```

`X:` 是电脑读卡时实际分配的盘符，脚本会自动识别，不需要改成 E:。

把 `.cube` 放进：

```
X:\LUT-IN\
```

然后双击卡根的：

```
run-lut-import.bat
```

它会：

- 扫描 `LUT-IN`（含子目录）里的 `.cube`；
- 生成 `nx300m-mod/looks/<key>/table.d4lut`；
- 追加 `looks.txt`；
- 已存在的 key 显示 `SKIP`，不会重复导入。

> 来源文件夹不要放在 `nx300m-mod/looks/` 里面，单独放卡根 `LUT-IN` 即可。

完成后安全弹出卡，插相机，拔电池 10 秒再开机。

---

## 批量安装（任意文件夹）

把所有 `.cube` 放进一个文件夹，例如 `D:\My LUTs`，然后双击：

```
run_batch.bat
```

按提示输入：

```
.cube 文件夹：D:\My LUTs
nx300m-mod：E:\nx300m-mod
```

或命令行：

```bat
python batch_install.py "D:\My LUTs" --mod-root E:\nx300m-mod
```

它会：

- 递归查找所有 `.cube`；
- 自动生成 key（文件名小写、非法字符转 `-`）；
- 逐个转成 4,380 B 的 `looks/<key>/table.d4lut`；
- 自动追加 `looks.txt`；
- 遇到同名 key 自动加 `-2`、`-3`；
- 已存在的 key 跳过，避免重复导入；
- 输出 `OK/SKIP/FAIL` 统计。

完成后安全弹出卡，插相机，拔电池 10 秒再开机即可在菜单里看到。

---

## 转换后怎么生效

1. 卡插电脑，完成转换；
2. 安全弹出；
3. 卡插相机，拔电池 10 秒，装回开机；
4. 短按背面 Delete/Custom；
5. 新 LUT 出现在列表里，选中后按 OK。

如果菜单里没有：

- 检查 `looks.txt` 是否真的追加；
- Key 是否和目录名一致；
- `table.d4lut` 是否正好 **4,380 字节**；
- `looks.txt` 是否是 UTF-8、无 BOM。

---

## 格式说明

`.cube` 文件行顺序是 **红最快、绿次之、蓝最慢**；D4 目标索引是：

```
index = (r * 9 + g) * 9 + b
```

每个通道写 729 个 10-bit 值，再补一个 0，三个平面共：

```
3 × 730 × 2 = 4,380 字节
```

工具会把输出限制在 `0..1023`，并校验三个填充字都为 0。

---

## 限制

- 只支持 **3D** `.cube`；1D shaper LUT 会直接报错；
- 不支持 `.3dl`、`.look`、`.xmp`；
- 不做原厂 LUT 组合（`C(x)=L(factory(x))`）；这里输出的是直接表；
- 不做色域/伽马转换；输入 `.cube` 应已经是目标色彩空间；
- `legacy`/`round` 是纯 Python 重采样；作者新版 `fit` 优化算法需要 `numpy`/`lut_resample`，本工具不包含。

---

## 文件

```
d4lut_tool.py      转换器 + GUI（单个）
batch_install.py   文件夹批量安装
run_gui.bat        Windows 单文件启动器
run_batch.bat      Windows 任意文件夹批量启动器
run_card_folder.bat Windows 卡上 LUT-IN 批量启动器
README.md          本说明
LICENSE            AGPL-3.0
```

---

## 许可与来源

- 原始 D4 布局和 `cube_to_d4.py`：  
  [YeJianbo/nx300m-mod](https://github.com/YeJianbo/nx300m-mod)，AGPL-3.0
- 本工具改编：AGPL-3.0，保留原项目署名。

相机固件、Samsung SDK、工厂 LUT 表不在本工具中。LUT 素材的版权归各自作者所有。
