#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""hollow_demote.py — 空心定理批量降级工具（默认 DRY-RUN，不写盘）。

把模板生成的 `X : True := trivial` 降级为文档占位注释（保留主张名与出处注释），
使「定理」声明层归零、主张线索保留。**破坏性操作**：
  - 默认只 dry-run 统计；
  - 真正写盘必须显式 `--apply` 且 `--confirm-token HOLLOW_DEMOTE_I_UNDERSTAND`；
  - 写盘前若 `backups/` 不存在则拒绝执行（备份前置）。

用法：
    python3 scripts/hollow_demote.py                        # dry-run（默认）
    python3 scripts/hollow_demote.py --root . --report framework/hollow_demote_dryrun.json
    python3 scripts/hollow_demote.py --apply --confirm-token HOLLOW_DEMOTE_I_UNDERSTAND
"""
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

# 与 hollow_guard.py 同一口径
HOLLOW = re.compile(
    r"^\s*(?:theorem|lemma|def|abbrev)\s+([\w'.]+)[^\n:]*:\s*True\s*:="
    r"\s*(?:trivial|by\s+trivial)\b",
    re.M,
)
# 紧邻其上的 docstring（可选）
DOC_PLUS_HOLLOW = re.compile(
    r"(^[ \t]*/--[^\n]*-/[ \t]*\n)?"
    r"([ \t]*(?:theorem|lemma|def|abbrev)\s+([\w'.]+)[^\n:]*:\s*True\s*:="
    r"\s*(?:trivial|by\s+trivial)\b)",
    re.M,
)
SCAN_ROOTS = ("sylva_formalization",)
CONFIRM = "HOLLOW_DEMOTE_I_UNDERSTAND"


def demote_block(name: str, doc: str) -> str:
    """定理+docstring → TODO 行注释块（合法 Lean 注释，无定理语义）。"""
    lines = []
    if doc.strip():
        body = doc.strip()
        if body.startswith("/--") and body.endswith("-/"):
            body = body[3:-2].strip()
        lines.append("-- TODO(doc): " + body)
    lines.append("-- TODO(claim): " + name + " — was theorem " + name + " : True := trivial")
    return "\n".join(lines)


def transform(text: str):
    """返回 (new_text, n_changed)。只处理 HOLLOW 形态，不碰真证明。"""
    n = 0

    def _sub(m):
        nonlocal n
        n += 1
        doc = m.group(1) or ""
        stmt = m.group(2)
        name = m.group(3)
        # 保留原缩进
        indent = re.match(r"[ \t]*", stmt).group(0)
        return demote_block(name, doc) if doc else indent + "-- TODO(claim): " + name

    new = DOC_PLUS_HOLLOW.sub(_sub, text)
    return new, n


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--report", default="framework/hollow_demote_dryrun.json")
    ap.add_argument("--apply", action="store_true", help="真正写盘（破坏性）")
    ap.add_argument("--limit", type=int, default=0, help="只处理前 N 个受影响文件（试点用）")
    ap.add_argument("--confirm-token", default="")
    args = ap.parse_args(argv)

    root = Path(args.root)
    if args.apply:
        if args.confirm_token != CONFIRM:
            print("REFUSED: --apply requires --confirm-token " + CONFIRM)
            return 2
        if not (root / "backups").is_dir():
            print("REFUSED: backups/ missing — create a backup first (robocopy/cp -r)")
            return 2

    per_file = {}
    total = 0
    samples = []
    for base in SCAN_ROOTS:
        b = root / base
        if not b.is_dir():
            continue
        for dp, dns, fns in os.walk(b):
            dns[:] = [d for d in dns if d != ".git"]
            for fn in fns:
                if not fn.endswith(".lean"):
                    continue
                p = Path(dp) / fn
                rel = str(p.relative_to(root)).replace("\\", "/")
                try:
                    t = p.read_text(encoding="utf-8", errors="replace")
                except Exception:
                    continue
                new, n = transform(t)
                if not n:
                    continue
                per_file[rel] = n
                total += n
                if len(samples) < 3:
                    m = DOC_PLUS_HOLLOW.search(t)
                    samples.append({
                        "file": rel,
                        "before": t[m.start():m.start() + 220] if m else t[:120],
                        "after": new[m.start():m.start() + 260] if m else new[:140],
                    })
                if args.apply and (not args.limit or len(per_file) <= args.limit):
                    p.write_text(new, encoding="utf-8")

    report = {
        "mode": "APPLY" if args.apply else "DRY_RUN",
        "scanned_roots": list(SCAN_ROOTS),
        "files_affected": len(per_file),
        "decls_to_demote": total,
        "samples": samples,
        "note": ("no files modified" if not args.apply
                 else "files rewritten; hollow_guard baseline must be updated downward"),
    }
    Path(args.report).parent.mkdir(parents=True, exist_ok=True)
    Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("mode:", report["mode"])
    print("files_affected:", len(per_file))
    print("decls_to_demote:", total)
    print("report:", args.report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
