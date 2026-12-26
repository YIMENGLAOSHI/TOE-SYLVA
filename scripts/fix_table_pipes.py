#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fix_table_pipes.py — 修复 Markdown 表格中未转义的 `|`

GitHub 管道表格按 `|` 分列，数学公式 `$|x|$`、行内代码 `{s : ℂ | ...}` 以及
Dirac 记号 `|0⟩` 中的竖线若不转义，会被误当作列分隔符（paper_lint E005）。
本脚本只在表格行内做等价转义：
  * 数学 `$...$` / `$$...$$` 内的 `|` → `\\vert `
  * 行内代码 `` `...` `` 内的 `|` → `\\|`
  * 仍多列的 Dirac 记号 `|...⟩` → `\\|...⟩`

用法：
    python3 scripts/fix_table_pipes.py --check   # 只报告
    python3 scripts/fix_table_pipes.py --fix     # 写盘
"""
from __future__ import annotations

import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import paper_lint as L  # noqa: E402

CODE_RE = re.compile(r"(`+)([^`]*?)\1")
MATH_RE = re.compile(r"\$([^$\n]+)\$")
BRAKET_RE = re.compile(r"\|([^|⟩\n]+)⟩")
ABS_RE = re.compile(r"(?<!\\)\|([^\s|](?:[^|]*?[^\s|])?)(?<!\\)\|")
BRACE_RE = re.compile(r"\{[^{}\n]*\|[^{}\n]*\}")


def esc_abs(m):
    return m.group(0).replace("|", r"\|")


def esc_brace(m):
    return m.group(0).replace("|", r"\|")


def esc_braket2(s):
    s = re.sub(r"\|([^|⟩\n]+)⟩", r"\\|\1⟩", s)
    return s.replace("|⟨", r"\|⟨").replace("⟩|", r"⟩\|").replace("「|」", r"「\|」")


STEPS = [
    lambda s: CODE_RE.sub(esc_code, s),
    lambda s: MATH_RE.sub(esc_math, s),
    esc_braket2,
    lambda s: ABS_RE.sub(esc_abs, s),
    lambda s: BRACE_RE.sub(esc_brace, s),
]


def ncol(s):
    s = s.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return len(re.split(r"(?<!\\)\|", s))


def esc_code(m):
    inner = re.sub(r"(?<!\\)\|", r"\\|", m.group(2))
    return f"{m.group(1)}{inner}{m.group(1)}"


def esc_math(m):
    inner = re.sub(r"(?<!\\)\|", r"\\vert ", m.group(1))
    return f"${inner}$"


def fix_row(row, target_cols=None):
    new = row
    for step in STEPS:
        cand = step(new)
        if target_cols is None:
            new = cand
        elif ncol(cand) >= target_cols:
            new = cand
            if ncol(new) == target_cols:
                break
    return new


def join_broken_rows(lines):
    """把表格行内被硬换行拆开的公式重新拼回一行（如 `$` 后换行接 `\\sim ...`）。"""
    i = 0
    while i < len(lines):
        line = lines[i]
        if (line.lstrip().startswith("|") and not line.rstrip("\n").rstrip().endswith("|")
                and i + 1 < len(lines)):
            nxt = lines[i + 1]
            if nxt.strip() and not nxt.lstrip().startswith(("|", "#", "---")):
                lines[i] = line.rstrip("\n") + nxt.lstrip("\n")
                del lines[i + 1]
                continue
        i += 1
    return lines


def process(rel, do_fix=False):
    path = os.path.join(ROOT, rel)
    text = L.read(path)
    lines = join_broken_rows(text.splitlines(keepends=True))
    joined = "".join(lines) != text
    # 找出表格块（基于原始行）
    i, changed, residual = 0, (1 if joined else 0), []
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[i + 1]):
            head = fix_row(lines[i].rstrip("\n"))
            if head != lines[i].rstrip("\n"):
                lines[i] = head + ("\n" if lines[i].endswith("\n") else "")
                changed += 1
            hc = ncol(head)
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                row = lines[j].rstrip("\n")
                if ncol(row) != hc:
                    fixed = fix_row(row, hc)
                    if ncol(fixed) == hc:
                        lines[j] = fixed + ("\n" if lines[j].endswith("\n") else "")
                        changed += 1
                    else:
                        residual.append((j + 1, ncol(fixed), hc))
                j += 1
            i = j
        else:
            i += 1
    if changed and do_fix:
        open(path, "w", encoding="utf-8").write("".join(lines))
    return changed, residual


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--fix", action="store_true")
    args = ap.parse_args()
    report = os.path.join(ROOT, "papers", "PAPER_LINT_REPORT.md")
    files = []
    if os.path.exists(report):
        for line in open(report, encoding="utf-8"):
            if "| E005 |" in line and "`" in line:
                files.append(line.split("`")[1])
    total, left = 0, []
    for rel in files:
        c, res = process(rel, do_fix=args.fix)
        total += c
        for ln, got, want in res:
            left.append(f"{rel}:{ln} 仍为 {got} 列（应为 {want}）")
        if c:
            print(f"[{'FIX' if args.fix else 'TODO'}] {rel}: 修复 {c} 行")
    print(f"修复行数: {total}; 仍不匹配: {len(left)}")
    for x in left:
        print("  ", x)
    return 0


if __name__ == "__main__":
    sys.exit(main())
