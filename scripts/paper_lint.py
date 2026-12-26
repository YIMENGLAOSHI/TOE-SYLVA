#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
paper_lint.py — 论文文件规范检查（只读）

依据 docs/PAPER_STANDARDS.md v1.0 检查论文类 Markdown 文件：
  E001 缺少标题（front-matter title 与正文 H1 均无）
  E002 front-matter 存在但缺少必备字段
  E003 独立公式定界符 $$ 数量为奇数（未闭合）
  E004 出现 GitHub 不渲染的 \\( \\) 或 \\[ \\] 定界符
  E005 表格列数与表头不一致
  E006 图片引用指向不存在的文件
  E007 公式编号 \\tag{x.y} 重复
  W001 有 front-matter title 但正文无 H1
  W002 无关键词
  W003 无参考文献章节
  W004 无版本历史表

用法：
    python3 scripts/paper_lint.py            # 写 papers/PAPER_LINT_REPORT.md
    python3 scripts/paper_lint.py --strict   # 有 ERROR 时退出码 1
    python3 scripts/paper_lint.py --quiet    # 只打印统计
"""
from __future__ import annotations

import argparse
import os
import re
import sys
from collections import Counter, defaultdict
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDE_DIRS = {".git", ".lake", "node_modules", "__pycache__", ".github"}

# 不纳入 lint 的路径（按相对路径前缀）：
#   - sylva_papers/backup/       冻结的历史备份，不修改
#   - academic/extracted/        自动抽取的中间产物
#   - verify_scripts/            验证脚本目录内的 Lean/说明文件
#   - 07-形式化代码/             以 .md 存放的 Lean 源码
EXCLUDE_PATH_PREFIXES = (
    "sylva_papers/backup/",
    "academic/extracted/",
    "papers/AI辅助证明_系列/verify_scripts/",
    "papers/room_temp_sc/organized/07-形式化代码/",
)

PAPER_PREFIXES = ("papers/", "sylva_papers/", "academic/", "releases/doc/", "framework/paper/")
NON_PAPER_RE = re.compile(
    r"(^README|^CONTENTS|^INDEX|^_|AUDIT|REPORT|CHECKLIST|MANIFEST|INVENTORY|"
    r"CATALOG|PLAN|ROADMAP|TASKS|NOTES|CHANGELOG|SUMMARY|STATUS|PROGRESS|"
    r"DUPLICATE|ERRATA|OPEN_PROBLEMS|BLIND_REGISTRY|CROSSREF|DOI_|SUBDIR|"
    r"verify_scripts|readme-|readme_|LEDGER|WORK_RECORD|HANDOVER)",
    re.IGNORECASE,
)
# 章节片段（由长综述拆分出的 *_secNN.md），无独立标题
FRAGMENT_RE = re.compile(r"_sec\d+\.md$", re.IGNORECASE)

FRONT_MATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$", re.MULTILINE)
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
TAG_RE = re.compile(r"\\tag\{([^}]+)\}")
FORBIDDEN_DELIM_RE = re.compile(r"(?<!\\)\\\(|(?<!\\)\\\[|\\\)|\\\]")

REQUIRED_FM = ("title", "date", "version", "author", "keywords")


def read(path):
    try:
        return open(path, encoding="utf-8", errors="replace").read().lstrip("\ufeff")
    except OSError:
        return ""


def is_paper_candidate(rel):
    if not rel.endswith(".md"):
        return False
    if not any(rel.startswith(p) for p in PAPER_PREFIXES):
        return False
    if any(rel.startswith(p) for p in EXCLUDE_PATH_PREFIXES):
        return False
    if FRAGMENT_RE.search(rel):
        return False
    base = os.path.basename(rel)
    if base.lower().startswith("readme") or NON_PAPER_RE.search(base):
        return False
    return True


def parse_fm(text):
    m = FRONT_MATTER_RE.match(text)
    if not m:
        return None
    keys = {}
    lines = m.group(1).splitlines()
    for i, line in enumerate(lines):
        if ":" in line and not line.startswith((" ", "\t", "-")):
            k, v = line.split(":", 1)
            v = v.strip()
            if not v:
                # YAML 块列表：后续缩进行视为有值
                nxt = lines[i + 1] if i + 1 < len(lines) else ""
                if nxt.startswith((" ", "\t", "-")):
                    v = "(block)"
            keys[k.strip()] = v
    return keys


def strip_code(text):
    """去掉围栏代码块，避免把代码里的 $ 计入公式。"""
    return re.sub(r"```.*?```", "", text, flags=re.DOTALL)


def table_issues(text):
    """检查管道表格列数一致性。返回问题列表 [(行号, 表头列数, 该行列数)]"""
    issues = []
    lines = text.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].strip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[i + 1]):
            def ncol(s):
                s = s.strip()
                if s.startswith("|"):
                    s = s[1:]
                if s.endswith("|"):
                    s = s[:-1]
                return len(re.split(r"(?<!\\)\|", s))
            header_cols = ncol(lines[i])
            j = i + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                c = ncol(lines[j])
                if c != header_cols:
                    issues.append((j + 1, header_cols, c))
                j += 1
            i = j
        else:
            i += 1
    return issues


def lint_file(rel):
    path = os.path.join(ROOT, rel)
    text = read(path)
    body = strip_code(text)
    fm = parse_fm(text)
    errors, warns = [], []
    if fm is None and not re.search(r"^#\s+\S", body, re.M):
        errors.append(("E001", "缺少标题：无 front-matter title 且无正文 H1"))
    if fm is not None:
        missing = [k for k in REQUIRED_FM if k not in fm or not fm[k]]
        if missing:
            errors.append(("E002", f"front-matter 缺必备字段: {', '.join(missing)}"))
        if not re.search(r"^#\s+\S", body, re.M):
            warns.append(("W001", "front-matter 有 title 但正文无 H1 标题"))
    if body.count("$$") % 2 == 1:
        errors.append(("E003", f"独立公式 $$ 数量为奇数（{body.count('$$')}）"))
    forb = FORBIDDEN_DELIM_RE.findall(body)
    if forb:
        errors.append(("E004", f"出现不渲染的 LaTeX 定界符 {len(forb)} 处"))
    tbad = table_issues(body)
    if tbad:
        first = tbad[0]
        errors.append(("E005", f"表格列数不一致 {len(tbad)} 行（首个：L{first[0]} 表头{first[1]}列/该行{first[2]}列）"))
    imgs = IMAGE_RE.findall(body)
    broken = []
    for src in imgs:
        if src.startswith(("http://", "https://", "data:")):
            continue
        target = os.path.normpath(os.path.join(os.path.dirname(path), src.split("#")[0]))
        if not os.path.exists(target):
            broken.append(src)
    if broken:
        errors.append(("E006", f"图片引用失效 {len(broken)} 处: {', '.join(broken[:3])}"))
    tags = TAG_RE.findall(body)
    dup = [t for t, c in Counter(tags).items() if c > 1]
    if dup:
        errors.append(("E007", f"公式编号重复: {', '.join(dup[:5])}"))
    if fm is not None and "keywords" not in fm and not re.search(r"\*\*关键词\*\*|Keywords", body):
        warns.append(("W002", "无关键词"))
    if not re.search(r"^#{1,3}\s*(参考文献|References)", body, re.M | re.I):
        warns.append(("W003", "无参考文献章节"))
    if not re.search(r"版本历史|Version History|Changelog", body, re.I):
        warns.append(("W004", "无版本历史表"))
    return {"path": rel, "errors": errors, "warnings": warns, "fm": fm is not None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--out", default=os.path.join(ROOT, "papers", "PAPER_LINT_REPORT.md"))
    args = ap.parse_args()

    results = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in filenames:
            rel = os.path.relpath(os.path.join(dirpath, fn), ROOT).replace(os.sep, "/")
            if is_paper_candidate(rel):
                results.append(lint_file(rel))
    results.sort(key=lambda r: r["path"])

    ec = Counter()
    wc = Counter()
    for r in results:
        for c, _ in r["errors"]:
            ec[c] += 1
        for c, _ in r["warnings"]:
            wc[c] += 1
    total_err = sum(len(r["errors"]) for r in results)
    total_warn = sum(len(r["warnings"]) for r in results)

    if not args.quiet:
        lines = []
        lines.append("# TOE-SYLVA 论文规范检查报告（自动生成）")
        lines.append("")
        lines.append(f"> 生成日期：{date.today().isoformat()} · 检查脚本：`scripts/paper_lint.py` · 规范：`docs/PAPER_STANDARDS.md` v1.0")
        lines.append(">")
        lines.append("> 只读检查，不修改正文。`E` 为错误（阻断），`W` 为警告（建议）。")
        lines.append("")
        lines.append("## 一、总览")
        lines.append("")
        lines.append(f"- 检查文件数：**{len(results)}**")
        lines.append(f"- 错误（E）：**{total_err}** 处，涉及 **{sum(1 for r in results if r['errors'])}** 个文件")
        lines.append(f"- 警告（W）：**{total_warn}** 处，涉及 **{sum(1 for r in results if r['warnings'])}** 个文件")
        lines.append("")
        lines.append("| 代码 | 含义 | 命中文件数 |")
        lines.append("|---|---|---|")
        meanings = {
            "E001": "缺少标题", "E002": "front-matter 缺必备字段", "E003": "$$ 未闭合",
            "E004": "禁用 LaTeX 定界符", "E005": "表格列数不一致", "E006": "图片引用失效",
            "E007": "公式编号重复", "W001": "有 front-matter 无 H1", "W002": "无关键词",
            "W003": "无参考文献章节", "W004": "无版本历史",
        }
        for code in sorted(set(ec) | set(wc)):
            n = ec.get(code, 0) + wc.get(code, 0)
            lines.append(f"| {code} | {meanings.get(code, '')} | {n} |")
        lines.append("")
        lines.append("## 二、错误明细（按文件）")
        lines.append("")
        if total_err == 0:
            lines.append("无。")
        else:
            lines.append("| 文件 | 代码 | 详情 |")
            lines.append("|---|---|---|")
            for r in results:
                for c, d in r["errors"]:
                    lines.append(f"| `{r['path']}` | {c} | {d.replace('|', '\\|')} |")
        lines.append("")
        lines.append("## 三、警告明细（前 200 条）")
        lines.append("")
        if total_warn == 0:
            lines.append("无。")
        else:
            lines.append("| 文件 | 代码 | 详情 |")
            lines.append("|---|---|---|")
            n = 0
            for r in results:
                for c, d in r["warnings"]:
                    if n >= 200:
                        break
                    lines.append(f"| `{r['path']}` | {c} | {d} |")
                    n += 1
            if total_warn > 200:
                lines.append(f"\n*（其余 {total_warn - 200} 条从略）*")
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("*本报告由 `scripts/paper_lint.py` 自动生成。*")
        with open(args.out, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")

    print(f"checked={len(results)} errors={total_err} warnings={total_warn}")
    for code, n in sorted(ec.items()):
        print(f"  {code}: {n} files")
    if args.strict and total_err:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
