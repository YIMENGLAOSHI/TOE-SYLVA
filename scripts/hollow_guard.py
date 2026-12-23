#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hollow_guard.py — 空心定理（`X : True := trivial`）守门器（棘轮模式）。

用途：防止空心定理存量继续增长。存量只许下降（棘轮），新增即失败。
零第三方依赖；输出可复算。

用法：
    python3 scripts/hollow_guard.py                # 基线核对（CI 用）
    python3 scripts/hollow_guard.py --update-baseline  # 人工确认后更新基线
    python3 scripts/hollow_guard.py --inventory framework/hollow_theorem_inventory.json

基线文件：framework/hollow_theorem_baseline.json
"""
import argparse
import datetime
import json
import os
import re
import sys
from pathlib import Path

HOLLOW = re.compile(
    r"^\s*(?:theorem|lemma|def|abbrev)\s+([\w'.]+)[^\n:]*:\s*True\s*:="
    r"\s*(?:trivial|by\s+trivial)\b",
    re.M,
)
SCAN_ROOTS = ("sylva_formalization",)
BASELINE = Path("framework/hollow_theorem_baseline.json")
INVENTORY = Path("framework/hollow_theorem_inventory.json")


def scan(root):
    per_file = {}
    total = 0
    for base in SCAN_ROOTS:
        b = os.path.join(root, base)
        if not os.path.isdir(b):
            continue
        for dp, dns, fns in os.walk(b):
            dns[:] = [d for d in dns if d != ".git"]
            for fn in fns:
                if not fn.endswith(".lean"):
                    continue
                p = os.path.join(dp, fn)
                rel = os.path.relpath(p, root).replace("\\", "/")
                try:
                    t = open(p, encoding="utf-8", errors="replace").read()
                except Exception:
                    continue
                n = len(HOLLOW.findall(t))
                if n:
                    per_file[rel] = n
                    total += n
    return per_file, total


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--update-baseline", action="store_true")
    ap.add_argument("--inventory", default=str(INVENTORY))
    args = ap.parse_args(argv)

    per_file, total = scan(args.root)
    top = sorted(per_file.items(), key=lambda kv: -kv[1])

    inv = {
        "generated": datetime.date.today().isoformat(),
        "total": total,
        "files_with_hollow": len(per_file),
        "top_files": [{"file": f, "count": n} for f, n in top[:500]],
    }
    os.makedirs(os.path.dirname(args.inventory) or ".", exist_ok=True)
    with open(args.inventory, "w", encoding="utf-8") as f:
        json.dump(inv, f, ensure_ascii=False, indent=1)

    if args.update_baseline:
        with open(BASELINE, "w", encoding="utf-8") as f:
            json.dump(
                {"total": total, "files_with_hollow": len(per_file),
                 "updated": datetime.date.today().isoformat()},
                f, ensure_ascii=False, indent=1,
            )
        print("baseline updated: total=%d files=%d" % (total, len(per_file)))
        return 0

    if not BASELINE.exists():
        print("NO_BASELINE: run with --update-baseline first (inventory written)")
        return 2
    bl = json.load(open(BASELINE, encoding="utf-8"))
    print("hollow total: now=%d baseline=%d" % (total, bl["total"]))
    if total > bl["total"]:
        print("FAIL: hollow theorems increased (+%d). 棘轮只许下降。" % (total - bl["total"]))
        return 1
    print("PASS: no increase (delta=%d)" % (total - bl["total"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
