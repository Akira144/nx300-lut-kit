#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
NX300 LUT converter: .cube -> table.d4lut

Adapted from YeJianbo/nx300m-mod tools/cube_to_d4.py (AGPL-3.0).
D4 layout: three 9x9x9 10-bit planes, 730 uint16 words per plane
(729 samples + one zero pad word), little-endian, 4380 bytes total.

Usage:
  python d4lut_tool.py input.cube output.d4lut
  python d4lut_tool.py input.cube --mod-root E:\\nx300m-mod --key my-lut --label "My LUT" --append-catalogue
  python d4lut_tool.py --gui
"""
from __future__ import annotations

import argparse
import math
import re
import shlex
import struct
import sys
from pathlib import Path

D4_SIZE = 9
D4_WORDS = D4_SIZE ** 3          # 729
D4_PLANE = D4_WORDS + 1          # 730, one pad word
D4_BYTES = D4_PLANE * 3 * 2      # 4380
METHODS = ("legacy", "round")


def load_cube(path: Path):
    size = None
    low, high = (0.0, 0.0, 0.0), (1.0, 1.0, 1.0)
    values = []
    text = path.read_text(encoding="utf-8-sig", errors="strict")
    for line_number, line in enumerate(text.splitlines(), 1):
        tokens = shlex.split(line, comments=True)
        if not tokens:
            continue
        key = tokens[0].upper()
        if key == "TITLE":
            continue
        if key in ("LUT_1D_SIZE", "LUT_1D_INPUT_RANGE"):
            raise ValueError("1D shaper LUT is not supported; export a 3D .cube")
        if key == "LUT_3D_SIZE":
            if size is not None or len(tokens) != 2:
                raise ValueError(f"line {line_number}: duplicate/invalid LUT_3D_SIZE")
            size = int(tokens[1])
            if not 2 <= size <= 129:
                raise ValueError("LUT_3D_SIZE must be 2..129")
        elif key in ("DOMAIN_MIN", "DOMAIN_MAX"):
            if len(tokens) != 4:
                raise ValueError(f"line {line_number}: domain needs 3 values")
            vec = tuple(float(x) for x in tokens[1:])
            if not all(math.isfinite(x) for x in vec):
                raise ValueError("non-finite domain")
            if key == "DOMAIN_MIN":
                low = vec
            else:
                high = vec
        else:
            if size is None or len(tokens) != 3:
                raise ValueError(f"line {line_number}: invalid cube row")
            row = tuple(float(x) for x in tokens)
            if not all(math.isfinite(x) for x in row):
                raise ValueError(f"line {line_number}: non-finite value")
            values.append(row)
    if size is None:
        raise ValueError("missing LUT_3D_SIZE")
    if len(values) != size ** 3:
        raise ValueError(f"incomplete cube: {len(values)} rows, expected {size ** 3}")
    if any(a >= b for a, b in zip(low, high)):
        raise ValueError("DOMAIN_MIN must be lower than DOMAIN_MAX")
    return size, low, high, values


def _sample_nearest(size, low, high, values, rgb):
    idx = []
    for v, a, b in zip(rgb, low, high):
        t = (v - a) / (b - a)
        t = min(1.0, max(0.0, t))
        idx.append(min(size - 1, max(0, int(round(t * (size - 1))))))
    # .cube rows: red fastest, then green, then blue
    return values[(idx[2] * size + idx[1]) * size + idx[0]]


def _sample_trilinear(size, low, high, values, rgb):
    coords = []
    for v, a, b in zip(rgb, low, high):
        t = (v - a) / (b - a)
        coords.append(min(size - 1.0, max(0.0, t * (size - 1))))
    i0 = [min(int(x), size - 2) for x in coords]
    f = [x - i for x, i in zip(coords, i0)]
    out = [0.0, 0.0, 0.0]
    for db in (0, 1):
        for dg in (0, 1):
            for dr in (0, 1):
                # .cube stores red fastest; D4 destination uses blue fastest.
                index = ((i0[2] + db) * size + i0[1] + dg) * size + i0[0] + dr
                weight = (f[0] if dr else 1 - f[0]) * (f[1] if dg else 1 - f[1]) * (f[2] if db else 1 - f[2])
                src = values[index]
                out[0] += src[0] * weight
                out[1] += src[1] * weight
                out[2] += src[2] * weight
    return tuple(out)


def compile_cube(cube, method="legacy"):
    size, low, high, values = cube
    if method not in METHODS:
        raise ValueError("unknown method")
    sample = _sample_nearest if method == "round" else _sample_trilinear
    planes = [[], [], []]
    for r in range(D4_SIZE):
        for g in range(D4_SIZE):
            for b in range(D4_SIZE):
                rgb = sample(size, low, high, values, (r / 8.0, g / 8.0, b / 8.0))
                for c in range(3):
                    word = math.floor(min(1.0, max(0.0, rgb[c])) * 1023.0 + 1e-9)
                    planes[c].append(word)
    data = b"".join(struct.pack("<730H", *(plane + [0])) for plane in planes)
    if len(data) != D4_BYTES:
        raise AssertionError("internal D4 size error")
    return data


def valid_key(key: str) -> bool:
    return bool(re.fullmatch(r"[a-z0-9][a-z0-9_-]{0,40}", key))


def catalogue_line(key: str, label: str) -> str:
    if "|" in label or not label.strip():
        raise ValueError("label must be non-empty and must not contain |")
    return f"{key}|{label.strip()}|0|0|0|0|0|0|0"


def write_catalogue(mod_root: Path, key: str, label: str, append: bool, backup=True):
    looks = mod_root / "looks.txt"
    line = catalogue_line(key, label)
    if not append:
        return line
    old = looks.read_text(encoding="utf-8-sig") if looks.exists() else ""
    for existing in old.splitlines():
        if existing.split("|", 1)[0].strip().lower() == key:
            raise FileExistsError(f"looks.txt already contains key: {key}")
    if old and not old.endswith("\n"):
        old += "\n"
    if backup and looks.exists():
        backup_path = looks.with_suffix(".txt.bak")
        backup_path.write_bytes(looks.read_bytes())
    looks.write_text(old + line + "\n", encoding="utf-8", newline="\n")
    return line


def convert_file(cube_path: Path, d4_path: Path, method="legacy"):
    cube = load_cube(cube_path)
    data = compile_cube(cube, method)
    d4_path.parent.mkdir(parents=True, exist_ok=True)
    d4_path.write_bytes(data)
    return data


def install_into_mod(cube_path: Path, mod_root: Path, key: str, label: str,
                     method="legacy", append_catalogue=False, backup_catalogue=True):
    if not valid_key(key):
        raise ValueError("key must match [a-z0-9][a-z0-9_-]{0,40}")
    table = mod_root / "looks" / key / "table.d4lut"
    data = convert_file(cube_path, table, method)
    line = write_catalogue(mod_root, key, label, append_catalogue, backup_catalogue)
    return table, data, line


def run_gui():
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
    except Exception as exc:
        raise SystemExit("Tkinter is unavailable; use the command line") from exc

    root = tk.Tk()
    root.title("NX300 LUT → D4")
    root.geometry("640x430")
    cube_var = tk.StringVar()
    mod_var = tk.StringVar()
    key_var = tk.StringVar()
    label_var = tk.StringVar()
    append_var = tk.BooleanVar(value=True)
    method_var = tk.StringVar(value="legacy")
    log = tk.Text(root, height=8, wrap="word")

    def pick_cube():
        p = filedialog.askopenfilename(title="选择 .cube", filetypes=[("Cube LUT", "*.cube"), ("All", "*.*")])
        if p:
            cube_var.set(p)
            if not key_var.get():
                key_var.set(re.sub(r"[^a-z0-9_-]+", "-", Path(p).stem.lower()).strip("-")[:40] or "new-lut")
            if not label_var.get():
                label_var.set(Path(p).stem)

    def pick_mod():
        p = filedialog.askdirectory(title="选择卡上的 nx300m-mod 目录")
        if p:
            mod_var.set(p)

    def do_convert():
        try:
            if not cube_var.get() or not mod_var.get() or not key_var.get() or not label_var.get():
                raise ValueError("请选择 .cube、nx300m-mod 目录，并填写 key/label")
            table, data, line = install_into_mod(Path(cube_var.get()), Path(mod_var.get()),
                                                 key_var.get().strip(), label_var.get().strip(),
                                                 method_var.get(), append_var.get())
            log.delete("1.0", "end")
            log.insert("end", f"已生成: {table}\n大小: {len(data)} B\n\nlooks.txt 行:\n{line}\n")
            messagebox.showinfo("完成", f"已生成 {table}\n{len(data)} B")
        except Exception as exc:
            messagebox.showerror("失败", str(exc))

    def copy_line():
        try:
            root.clipboard_clear()
            root.clipboard_append(catalogue_line(key_var.get().strip(), label_var.get().strip()))
        except Exception as exc:
            messagebox.showerror("失败", str(exc))

    ttk.Label(root, text=".cube 文件").place(x=12, y=12)
    ttk.Entry(root, textvariable=cube_var, width=60).place(x=110, y=10)
    ttk.Button(root, text="选择", command=pick_cube).place(x=555, y=8)

    ttk.Label(root, text="nx300m-mod").place(x=12, y=48)
    ttk.Entry(root, textvariable=mod_var, width=60).place(x=110, y=46)
    ttk.Button(root, text="选择", command=pick_mod).place(x=555, y=44)

    ttk.Label(root, text="Key").place(x=12, y=84)
    ttk.Entry(root, textvariable=key_var, width=30).place(x=110, y=82)
    ttk.Label(root, text="显示名称").place(x=330, y=84)
    ttk.Entry(root, textvariable=label_var, width=28).place(x=400, y=82)

    ttk.Label(root, text="方法").place(x=12, y=120)
    ttk.Combobox(root, textvariable=method_var, values=METHODS, state="readonly", width=12).place(x=110, y=118)
    ttk.Checkbutton(root, text="写入 looks.txt（先备份）", variable=append_var).place(x=260, y=118)

    ttk.Button(root, text="转换并安装", command=do_convert).place(x=12, y=158)
    ttk.Button(root, text="复制 looks.txt 行", command=copy_line).place(x=150, y=158)
    log.place(x=12, y=200, width=616, height=210)
    root.mainloop()


def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]
    if argv == ["--gui"]:
        run_gui()
        return 0
    parser = argparse.ArgumentParser(description="Convert .cube to NX300 table.d4lut")
    parser.add_argument("cube", type=Path, nargs="?")
    parser.add_argument("output", type=Path, nargs="?")
    parser.add_argument("--mod-root", type=Path, help="nx300m-mod directory; writes looks/<key>/table.d4lut")
    parser.add_argument("--key")
    parser.add_argument("--label")
    parser.add_argument("--append-catalogue", action="store_true")
    parser.add_argument("--method", choices=METHODS, default="legacy")
    args = parser.parse_args(argv)
    if not args.cube:
        parser.error("input .cube is required (or use --gui)")
    try:
        if args.mod_root:
            if not args.key or not args.label:
                parser.error("--key and --label are required with --mod-root")
            table, data, line = install_into_mod(args.cube, args.mod_root, args.key, args.label,
                                                 args.method, args.append_catalogue)
            print(f"table={table} bytes={len(data)}")
            print(f"looks.txt: {line}")
        else:
            if not args.output:
                parser.error("output .d4lut is required without --mod-root")
            data = convert_file(args.cube, args.output, args.method)
            print(f"table={args.output} bytes={len(data)}")
        return 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
