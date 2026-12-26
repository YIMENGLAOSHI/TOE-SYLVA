#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
normalize_frontmatter.py — 把论文 Markdown 的 YAML front-matter 规范到统一字段

依据 docs/PAPER_STANDARDS.md §2：
  * 统一使用小写规范键：title / title_en / author / affiliation / date / version / keywords / status / language
  * 将历史别名（Title-CN、Title-EN、Author、Date、title_cn 等）改为规范键
  * 缺失的 version 补 "v1.0"（文件名含 _v2_ 的补 "v2.0"）
  * 缺失的 keywords 从正文「**关键词：**」/「**Keywords:**」行提取为 YAML 列表

只改 front-matter 区块，不触碰正文；--fix 才写盘。
用法：
    python3 scripts/normalize_frontmatter.py --check
    python3 scripts/normalize_frontmatter.py --fix
"""
from __future__ import annotations

import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDE_DIRS = {".git", ".lake", "node_modules", "__pycache__", ".github"}
PAPER_PREFIXES = ("papers/", "sylva_papers/", "academic/", "releases/doc/", "framework/paper/")
FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)

ALIASES = {
    "Title-CN": "title", "Title-EN": "title_en", "Author": "author",
    "Affiliation": "affiliation", "Date": "date", "Category": "category",
    "title_cn": "title", "Keywords": "keywords",
    "Status": "status", "Version": "version", "Language": "language",
    "authors": "author", "submission_date": "date", "Affiliations": "affiliation",
}
REQUIRED = ("title", "author", "date", "version", "keywords")


def candidates():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in filenames:
            if not fn.endswith(".md"):
                continue
            rel = os.path.relpath(os.path.join(dirpath, fn), ROOT).replace(os.sep, "/")
            if rel.startswith("sylva_papers/backup/"):
                continue
            if any(rel.startswith(p) for p in PAPER_PREFIXES):
                yield rel


def extract_keywords(body):
    m = re.search(r"\*\*(?:关键词|Keywords)\s*[:：]?\*\*\s*[:：]?\s*(.+)", body, re.I)
    if not m:
        m = re.search(r"^(?:关键词|Keywords)\s*[:：]\s*(.+)$", body, re.M | re.I)
    if not m:
        return None
    raw = m.group(1).strip().strip("*").strip()
    parts = [p.strip().strip("。.;；") for p in re.split(r"[；;，,、]", raw) if p.strip()]
    return parts[:12] if parts else None


def normalize(rel):
    path = os.path.join(ROOT, rel)
    text = open(path, encoding="utf-8", errors="replace").read()
    m = FM_RE.match(text)
    if not m:
        return None
    fm_lines = m.group(1).splitlines()
    body = text[m.end():]
    new_lines, seen, changed = [], set(), False
    for line in fm_lines:
        mm = re.match(r"^([A-Za-z][\w-]*)\s*:\s*(.*)$", line)
        if mm and mm.group(1) in ALIASES:
            key = ALIASES[mm.group(1)]
            if key in seen:
                changed = True
                continue
            new_lines.append(f"{key}: {mm.group(2)}")
            seen.add(key)
            changed = True
        else:
            if mm:
                seen.add(mm.group(1))
            new_lines.append(line)
    added = []
    if "version" not in seen:
        ver = "v2.0" if re.search(r"_v2_", rel) else "v1.0"
        new_lines.append(f'version: "{ver}"')
        added.append("version")
    if "keywords" not in seen:
        kws = extract_keywords(body)
        if kws:
            new_lines.append("keywords:")
            new_lines.extend(f'  - "{k}"' for k in kws)
            added.append("keywords")
    if not changed and not added:
        return None
    new_text = "---\n" + "\n".join(new_lines) + "\n---\n" + body
    return new_text, added, changed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    n = 0
    for rel in sorted(candidates()):
        res = normalize(rel)
        if not res:
            continue
        new_text, added, changed = res
        n += 1
        print(f"[{'FIX' if args.fix else 'TODO'}] {rel}: added={added} renamed={changed}")
        if args.fix:
            open(os.path.join(ROOT, rel), "w", encoding="utf-8").write(new_text)
    print("files needing normalization:", n)
    return 0


if __name__ == "__main__":
    sys.exit(main())
