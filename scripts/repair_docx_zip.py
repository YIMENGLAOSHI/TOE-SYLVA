#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
repair_docx_zip.py — 修复 Word (.docx) 压缩包中 CRC 字段损坏的条目

背景：仓库部分 .docx 的 word/footnotes.xml 以 STORED 方式保存，内容为合法 XML，
      但 ZIP 中央目录/本地头中的 CRC-32 字段写错，导致 python-docx / Word 报
      "Bad CRC-32 for file 'word/footnotes.xml'"。

做法：逐条目读取原始字节（STORED 直接取原始段；DEFLATED 用 zlib 解压），
      用正确 CRC 重新打包为新的 zip（保留原压缩方式与文件名），原子替换原文件。
      仅在 --fix 时写盘；默认只检查。

用法：
    python3 scripts/repair_docx_zip.py --check
    python3 scripts/repair_docx_zip.py --fix
"""
from __future__ import annotations

import argparse
import os
import shutil
import struct
import sys
import tempfile
import zipfile
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDE_DIRS = {".git", ".lake", "node_modules", "__pycache__"}


def find_docx():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in filenames:
            if fn.lower().endswith(".docx"):
                out.append(os.path.join(dirpath, fn))
    return sorted(out)


def raw_entry_bytes(zf, path, info):
    """绕过 CRC 校验读取条目原始内容。"""
    with open(path, "rb") as f:
        f.seek(info.header_offset)
        head = f.read(30)
        if len(head) < 30:
            raise ValueError("truncated local header")
        sig, _, _, _, _, _, _, _, _, nlen, elen = struct.unpack("<IHHHHHIIIHH", head)
        if sig != 0x04034B50:
            raise ValueError("bad local header signature")
        f.seek(info.header_offset + 30 + nlen + elen)
        data = f.read(info.compress_size)
    if info.compress_type == zipfile.ZIP_STORED:
        return data
    if info.compress_type == zipfile.ZIP_DEFLATED:
        return zlib.decompress(data, -15)
    raise ValueError(f"unsupported compression {info.compress_type}")


def check_file(path):
    """返回 [(entry, 问题)]"""
    problems = []
    try:
        zf = zipfile.ZipFile(path)
    except Exception as exc:  # noqa: BLE001
        return [("<zip>", str(exc))]
    with zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            try:
                data = zf.read(info.filename)
            except Exception as exc:  # noqa: BLE001
                problems.append((info.filename, str(exc)))
                continue
            if (zlib.crc32(data) & 0xFFFFFFFF) != info.CRC:
                problems.append((info.filename, "CRC mismatch"))
    return problems


def fix_file(path):
    """重建 zip：所有条目用实际内容重新写入，返回是否修改。"""
    problems = check_file(path)
    if not problems:
        return False
    with zipfile.ZipFile(path) as zf:
        entries = []
        for info in zf.infolist():
            if info.is_dir():
                continue
            try:
                data = zf.read(info.filename)
            except Exception:  # noqa: BLE001
                data = raw_entry_bytes(zf, path, info)
            entries.append((info.filename, data, info.compress_type, info.date_time))
    fd, tmp = tempfile.mkstemp(suffix=".docx", dir=os.path.dirname(path))
    os.close(fd)
    try:
        with zipfile.ZipFile(tmp, "w") as out:
            for name, data, ctype, dt in entries:
                zi = zipfile.ZipInfo(name, date_time=dt)
                zi.compress_type = ctype if ctype in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED) else zipfile.ZIP_DEFLATED
                zi.external_attr = 0o600 << 16
                out.writestr(zi, data)
        shutil.move(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只检查")
    ap.add_argument("--fix", action="store_true", help="修复损坏条目")
    args = ap.parse_args()
    files = find_docx()
    bad = 0
    for f in files:
        probs = check_file(f)
        rel = os.path.relpath(f, ROOT)
        if probs:
            bad += 1
            print(f"[BAD ] {rel}: " + "; ".join(f"{n}: {m}" for n, m in probs[:4]))
            if args.fix:
                changed = fix_file(f)
                after = check_file(f)
                print(f"       -> fixed={changed} remaining={len(after)}")
        else:
            print(f"[OK  ] {rel}")
    print(f"docx={len(files)} bad={bad}")
    return 1 if (bad and not args.fix) else 0


if __name__ == "__main__":
    sys.exit(main())
