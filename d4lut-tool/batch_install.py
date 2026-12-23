#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Batch install all .cube files from a folder into an NX300 nx300m-mod tree.

Example:
  python batch_install.py "D:\\My LUTs" --mod-root E:\\nx300m-mod
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
import time
from pathlib import Path

from d4lut_tool import METHODS, install_into_mod, valid_key

# NX300M/author built-in styles must stay in the menu. They are not owned by
# the user's LUT-IN folder and must survive every replace import.
DEFAULT_KEYS = {
    "nx-original-sunlight",
    "nx-original-clearblue",
    "nx-original-softcolor",
    "nx-original-coolnight",
    "nx300-hard-mono",
    "nx300-adjust-base",
}


def replace_looks(mod_root: Path, backup: bool = True):
    """Replace user looks, but preserve the author's built-in styles."""
    looks = mod_root / "looks"
    stamp = time.strftime("%Y%m%d-%H%M%S")
    backup_path = mod_root / f"looks.old-{stamp}" if backup else None
    catalogue = mod_root / "looks.txt"
    old_lines = []
    if catalogue.exists():
        old_lines = [line for line in catalogue.read_text(encoding="utf-8-sig").splitlines() if "|" in line]
    default_lines = [line for line in old_lines
                     if line.split("|", 1)[0].strip().lower() in DEFAULT_KEYS]

    if looks.exists():
        if backup:
            looks.rename(backup_path)
        else:
            for item in list(looks.iterdir()):
                if item.is_dir() and item.name in DEFAULT_KEYS:
                    continue
                if item.is_dir():
                    shutil.rmtree(item)
                else:
                    item.unlink()
    else:
        looks.mkdir(parents=True, exist_ok=True)

    # If we moved the whole tree aside, copy the built-ins back into the fresh
    # menu. If no backup was requested, they were left in place above.
    if backup and backup_path and backup_path.is_dir():
        for key in DEFAULT_KEYS:
            src = backup_path / key
            dst = looks / key
            if src.is_dir() and not dst.exists():
                shutil.copytree(src, dst)

    if catalogue.exists() and backup:
        shutil.copy2(catalogue, mod_root / "looks.txt.bak")
    elif not backup:
        bak = mod_root / "looks.txt.bak"
        if bak.exists():
            bak.unlink()
    catalogue.write_text(("\n".join(default_lines) + "\n") if default_lines else "",
                         encoding="utf-8", newline="\n")

    # Old favorites and the saved selection can point at looks that no longer
    # exist. Remove or back them up so the new menu starts clean and boot does
    # not try to restore a removed table. Built-in styles are not affected.
    state = mod_root / ".state"
    if state.is_dir():
        state_backup = mod_root / f"state.old-{stamp}" if backup else None
        if backup:
            state_backup.mkdir(parents=True, exist_ok=True)
        for item in sorted(state.iterdir()):
            if item.name.startswith(("lut-choice", "lut-favorites", "lut-preset-")):
                if backup:
                    item.rename(state_backup / item.name)
                elif item.is_dir():
                    shutil.rmtree(item)
                else:
                    item.unlink()
    return backup_path


def sanitize_key(name: str) -> str:
    key = re.sub(r"[^a-z0-9_-]+", "-", name.lower()).strip("-")[:40]
    return key or "new-lut"


def existing_keys(mod_root: Path) -> set[str]:
    path = mod_root / "looks.txt"
    if not path.exists():
        return set()
    keys = set()
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        if "|" in line:
            keys.add(line.split("|", 1)[0].strip().lower())
    return keys


def unique_key(base: str, used: set[str]) -> str:
    key = base
    n = 2
    while key in used or not valid_key(key):
        key = f"{base[:36]}-{n}"
        n += 1
    used.add(key)
    return key


def main(argv=None):
    parser = argparse.ArgumentParser(description="Batch .cube -> NX300 looks")
    parser.add_argument("input_dir", type=Path)
    parser.add_argument("--mod-root", type=Path, required=True, help="nx300m-mod directory")
    parser.add_argument("--method", choices=METHODS, default="legacy")
    parser.add_argument("--append-catalogue", action="store_true", default=True)
    parser.add_argument("--replace", action="store_true",
                        help="back up and remove all old looks, then import only this folder")
    parser.add_argument("--no-backup", action="store_true",
                        help="with --replace, delete old looks/state instead of keeping .old backups")
    args = parser.parse_args(argv)

    root = args.input_dir
    if not root.is_dir():
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    cubes = sorted(root.rglob("*.cube"))
    if not cubes:
        print(f"error: no .cube under {root}", file=sys.stderr)
        return 2
    if args.replace:
        backup = replace_looks(args.mod_root, backup=not args.no_backup)
        if backup:
            print(f"REPLACE old looks -> {backup}")
        else:
            print("REPLACE old looks removed (no backup)")

    used = existing_keys(args.mod_root)
    existing = set(used)
    ok = 0
    failed = 0
    skipped = 0
    for cube in cubes:
        base = sanitize_key(cube.stem)
        if base in existing:
            print(f"SKIP {cube.name}: key already in looks.txt: {base}")
            skipped += 1
            continue
        key = unique_key(base, used)
        label = cube.stem.strip() or key
        try:
            table, data, line = install_into_mod(
                cube, args.mod_root, key, label, args.method, args.append_catalogue,
                backup_catalogue=not args.no_backup)
            print(f"OK  {cube.name} -> {key} ({len(data)} B)\n    {line}")
            ok += 1
        except Exception as exc:
            print(f"FAIL {cube.name}: {exc}", file=sys.stderr)
            failed += 1
    print(f"\ndone: ok={ok} skipped={skipped} failed={failed} -> {args.mod_root}")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
