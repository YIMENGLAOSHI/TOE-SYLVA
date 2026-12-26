#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
paper_inventory.py — 全仓库论文文件编目与体检（只读）

扫描 TOE-SYLVA 仓库中的论文类文件（.md / .docx / .pdf / .tex），输出：
  - papers/PAPER_INVENTORY.json   机器可读清单（含每文件体检指标）
  - papers/PAPER_CATALOG.md       人类可读目录（按类别 / 格式汇总）

用法：
    python3 scripts/paper_inventory.py            # 生成两份清单
    python3 scripts/paper_inventory.py --check    # 只打印统计，不写文件

设计原则：
  * 只读扫描，不修改任何论文正文；
  * 缺失的元数据一律记为 null，不臆造；
  * 与仓库既有治理口径一致：CANONICAL / DRAFT / DEPRECATED / REFERENCE。
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDE_DIRS = {".git", ".lake", "node_modules", "__pycache__", ".github"}

# 论文类目录（相对仓库根）→ 类别
CATEGORY_RULES = [
    ("papers/", "论文·主题研究"),
    ("sylva_papers/", "论文·SYLVA 系列"),
    ("academic/", "学术·arXiv/合集"),
    ("releases/doc/", "发布文档"),
    ("framework/paper/", "论文·形式化治理"),
    ("sylva_formalization/SylvaFormalization/arxiv_submission/", "论文·arXiv 投稿"),
]

# 非论文（索引/审计/清单/说明）文件名模式
NON_PAPER_RE = re.compile(
    r"(^README|^CONTENTS|^INDEX|^_|AUDIT|REPORT|CHECKLIST|MANIFEST|INVENTORY|"
    r"CATALOG|PLAN|ROADMAP|TASKS|NOTES|CHANGELOG|SUMMARY|STATUS|PROGRESS|"
    r"DUPLICATE|ERRATA|OPEN_PROBLEMS|BLIND_REGISTRY|CROSSREF|DOI_|SUBDIR|"
    r"verify_scripts|readme-|readme_|LEDGER|WORK_RECORD|HANDOVER)",
    re.IGNORECASE,
)

FRONT_MATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$", re.MULTILINE)
DISPLAY_MATH_RE = re.compile(r"\$\$(.+?)\$\$", re.DOTALL)
INLINE_MATH_RE = re.compile(r"(?<!\$)\$(?!\$)([^$\n]+?)\$(?!\$)")
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
TABLE_ROW_RE = re.compile(r"^\s*\|.*\|\s*$", re.MULTILINE)
CJK_RE = re.compile(r"[\u4e00-\u9fff]")


def category_of(rel: str) -> str:
    for prefix, name in CATEGORY_RULES:
        if rel.startswith(prefix):
            return name
    return "其他"


def is_paper_candidate(rel: str, ext: str) -> bool:
    if ext == ".tex":
        return rel.startswith(("academic/", "framework/paper/", "sylva_formalization/SylvaFormalization/arxiv_submission/"))
    if ext in (".docx", ".pdf"):
        return True
    if ext != ".md":
        return False
    if not any(rel.startswith(p) for p, _ in CATEGORY_RULES):
        return False
    base = os.path.basename(rel)
    # 目录内的 README 不算论文
    if base.lower().startswith("readme"):
        return False
    if NON_PAPER_RE.search(base):
        return False
    return True


def parse_front_matter(text: str):
    m = FRONT_MATTER_RE.match(text)
    if not m:
        return None
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith((" ", "\t", "-")):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip().strip('"').strip("'")
    return fm


def scan_md(path: str):
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return None
    fm = parse_front_matter(text)
    headings = HEADING_RE.findall(text)
    h1 = [h for lvl, h in headings if lvl == "#"]
    h2 = [h for lvl, h in headings if lvl == "##"]
    title = (fm or {}).get("title") or (h1[0].strip() if h1 else None)
    if title:
        title = title.strip('"').strip("'")
    cjk = len(CJK_RE.findall(text))
    lang = "zh" if cjk > max(50, len(text) * 0.02) else "en"
    body = FRONT_MATTER_RE.sub("", text, count=1) if fm else text
    status = None
    for s in ("CANONICAL", "DEPRECATED", "DRAFT", "REFERENCE"):
        if s in text[:4000]:
            status = s
            break
    imgs = IMAGE_RE.findall(body)
    broken_imgs = []
    for src in imgs:
        if src.startswith(("http://", "https://", "data:")):
            continue
        target = os.path.normpath(os.path.join(os.path.dirname(path), src.split("#")[0]))
        if not os.path.exists(target):
            broken_imgs.append(src)
    return {
        "title": title,
        "language": lang,
        "status": status,
        "has_front_matter": bool(fm),
        "front_matter_keys": sorted(fm.keys()) if fm else [],
        "lines": text.count("\n") + 1,
        "chars": len(text),
        "headings": len(headings),
        "h1": len(h1),
        "h2": len(h2),
        "images": len(imgs),
        "broken_images": broken_imgs,
        "tables": len(TABLE_ROW_RE.findall(body)),
        "display_math": len(DISPLAY_MATH_RE.findall(body)),
        "inline_math": len(INLINE_MATH_RE.findall(body)),
        "has_toc": bool(re.search(r"^#+\s*(目录|Contents|Table of Contents)", body, re.M | re.I)),
    }


def scan_docx(path: str):
    try:
        from docx import Document
        d = Document(path)
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}
    heads = [p.text.strip() for p in d.paragraphs if p.style.name.startswith("Heading") and p.text.strip()]
    text = "\n".join(p.text for p in d.paragraphs)
    cp = d.core_properties
    return {
        "title": (cp.title or "").strip() or (d.paragraphs[0].text.strip()[:120] if d.paragraphs else None),
        "language": "zh" if len(CJK_RE.findall(text)) > max(20, len(text) * 0.02) else "en",
        "paragraphs": len(d.paragraphs),
        "chars": len(text),
        "headings": len(heads),
        "tables": len(d.tables),
        "images": len(d.inline_shapes),
        "core_title": cp.title or None,
        "core_author": cp.author or None,
        "core_subject": cp.subject or None,
    }


def scan_pdf(path: str):
    try:
        try:
            from pypdf import PdfReader
        except ImportError:
            from PyPDF2 import PdfReader
        r = PdfReader(path)
        meta = r.metadata or {}
        return {
            "pages": len(r.pages),
            "title": (meta.get("/Title") or "").strip() or None,
            "author": (meta.get("/Author") or "").strip() or None,
            "producer": (meta.get("/Producer") or "").strip() or None,
        }
    except Exception as exc:  # noqa: BLE001
        return {"error": str(exc)}


def scan_tex(path: str):
    try:
        text = open(path, encoding="utf-8", errors="replace").read()
    except OSError:
        return None
    m = re.search(r"\\title\{(.+?)\}", text, re.DOTALL)
    title = re.sub(r"\s+", " ", m.group(1)).strip() if m else None
    return {
        "title": title,
        "language": "zh" if len(CJK_RE.findall(text)) > max(50, len(text) * 0.02) else "en",
        "lines": text.count("\n") + 1,
        "chars": len(text),
        "sections": len(re.findall(r"\\section\{", text)),
        "figures": len(re.findall(r"\\begin\{figure", text)),
        "tables": len(re.findall(r"\\begin\{table", text)),
    }


def collect():
    entries = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext not in (".md", ".docx", ".pdf", ".tex"):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, ROOT).replace(os.sep, "/")
            if not is_paper_candidate(rel, ext):
                continue
            e = {
                "path": rel,
                "format": ext.lstrip("."),
                "category": category_of(rel),
                "size_bytes": os.path.getsize(full),
                "modified": date.fromtimestamp(os.path.getmtime(full)).isoformat(),
            }
            if ext == ".md":
                e.update(scan_md(full) or {"error": "unreadable"})
            elif ext == ".docx":
                e.update(scan_docx(full))
            elif ext == ".pdf":
                e.update(scan_pdf(full))
            elif ext == ".tex":
                e.update(scan_tex(full) or {"error": "unreadable"})
            entries.append(e)
    entries.sort(key=lambda x: (x["category"], x["path"]))
    return entries


def build_catalog(entries):
    from collections import Counter, defaultdict

    by_fmt = Counter(e["format"] for e in entries)
    by_cat = Counter(e["category"] for e in entries)
    lines = []
    lines.append("# TOE-SYLVA 论文文件总目录（自动生成）")
    lines.append("")
    lines.append(f"> 生成日期：{date.today().isoformat()} · 生成脚本：`scripts/paper_inventory.py` · 机器可读版：`papers/PAPER_INVENTORY.json`")
    lines.append(">")
    lines.append("> 本目录只做编目与体检，不改动论文正文。文件可信度分级沿用仓库既有口径：CANONICAL / DRAFT / DEPRECATED / REFERENCE。")
    lines.append("")
    lines.append("## 一、总量统计")
    lines.append("")
    lines.append("| 格式 | 数量 | 说明 |")
    lines.append("|---|---|---|")
    fmt_desc = {"md": "Markdown 论文与理论文档", "docx": "Word 论文/教材/报告", "pdf": "PDF 定稿/杂志/投稿", "tex": "LaTeX 源文件"}
    for fmt in ("md", "docx", "pdf", "tex"):
        if by_fmt.get(fmt):
            lines.append(f"| `.{fmt}` | {by_fmt[fmt]} | {fmt_desc[fmt]} |")
    lines.append(f"| **合计** | **{len(entries)}** | |")
    lines.append("")
    lines.append("### 按类别")
    lines.append("")
    lines.append("| 类别 | 文件数 | md | docx | pdf | tex |")
    lines.append("|---|---|---|---|---|---|")
    cat_fmt = defaultdict(Counter)
    for e in entries:
        cat_fmt[e["category"]][e["format"]] += 1
    for cat, n in by_cat.most_common():
        c = cat_fmt[cat]
        lines.append(f"| {cat} | {n} | {c.get('md', 0)} | {c.get('docx', 0)} | {c.get('pdf', 0)} | {c.get('tex', 0)} |")
    lines.append("")

    # 核心 TOE 论文
    core = [e for e in entries if e["format"] == "md" and e["path"].startswith("papers/") and "/" not in e["path"][len("papers/"):]]
    core = [e for e in core if e.get("title")]
    lines.append("## 二、TOE 核心论文（papers/ 顶层）")
    lines.append("")
    lines.append("| 文件 | 标题 | 语言 | 行数 | 图 | 表 | 状态 |")
    lines.append("|---|---|---|---|---|---|---|")
    for e in sorted(core, key=lambda x: x["path"]):
        t = (e.get("title") or "").replace("|", "\\|")[:70]
        lines.append(
            f"| [`{os.path.basename(e['path'])}`]({e['path']}) | {t} | {e.get('language', '')} | "
            f"{e.get('lines', '')} | {e.get('images', '')} | {e.get('tables', '')} | {e.get('status') or '—'} |"
        )
    lines.append("")

    # Word 文件
    lines.append("## 三、Word 文件（.docx）")
    lines.append("")
    lines.append("| 文件 | 标题 | 段落 | 标题数 | 图 | 表 | 备注 |")
    lines.append("|---|---|---|---|---|---|---|")
    for e in entries:
        if e["format"] != "docx":
            continue
        note = f"⚠️ {e['error']}" if e.get("error") else ("缺核心属性" if not e.get("core_title") else "")
        t = (e.get("title") or "").replace("|", "\\|")[:60]
        lines.append(
            f"| [`{e['path']}`]({e['path']}) | {t} | {e.get('paragraphs', '—')} | {e.get('headings', '—')} | "
            f"{e.get('images', '—')} | {e.get('tables', '—')} | {note} |"
        )
    lines.append("")

    # PDF 文件
    lines.append("## 四、PDF 文件（.pdf）")
    lines.append("")
    lines.append("| 文件 | 页数 | 标题 | 作者 | 生成器 |")
    lines.append("|---|---|---|---|---|")
    for e in entries:
        if e["format"] != "pdf":
            continue
        lines.append(
            f"| [`{e['path']}`]({e['path']}) | {e.get('pages', '—')} | {(e.get('title') or '—')[:50]} | "
            f"{(e.get('author') or '—')[:30]} | {(e.get('producer') or '—')[:40]} |"
        )
    lines.append("")

    # 体检问题汇总
    lines.append("## 五、体检问题汇总（只读扫描）")
    lines.append("")
    md_entries = [e for e in entries if e["format"] == "md"]
    no_title = [e for e in md_entries if not e.get("title")]
    no_h1 = [e for e in md_entries if e.get("h1", 0) == 0]
    broken = [e for e in md_entries if e.get("broken_images")]
    docx_err = [e for e in entries if e["format"] == "docx" and e.get("error")]
    pdf_no_meta = [e for e in entries if e["format"] == "pdf" and not e.get("error") and not e.get("title")]
    lines.append("| 问题 | 数量 | 说明 |")
    lines.append("|---|---|---|")
    lines.append(f"| Markdown 无标题（无 front-matter title 且无 H1） | {len(no_title)} | 建议补标题或归入非论文类 |")
    lines.append(f"| Markdown 无 H1 标题 | {len(no_h1)} | 仅 front-matter 有 title 也算缺失正文标题 |")
    lines.append(f"| Markdown 图片引用失效 | {len(broken)} | 需修复相对路径 |")
    lines.append(f"| Word 文件无法解析 | {len(docx_err)} | 压缩包 CRC 损坏，需重新导出 |")
    lines.append(f"| PDF 缺标题元数据 | {len(pdf_no_meta)} | 建议补 /Title |")
    lines.append("")
    if docx_err:
        lines.append("无法解析的 Word 文件：")
        for e in docx_err:
            lines.append(f"- `{e['path']}` — {e['error']}")
        lines.append("")
    if broken:
        lines.append("图片引用失效的 Markdown（前 30 个）：")
        for e in broken[:30]:
            lines.append(f"- `{e['path']}` → {', '.join(e['broken_images'][:3])}")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("*本目录由 `scripts/paper_inventory.py` 自动生成；如需更新请重新运行脚本。*")
    return "\n".join(lines) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="只打印统计，不写文件")
    args = ap.parse_args()
    entries = collect()
    if args.check:
        from collections import Counter
        print("total", len(entries), dict(Counter(e["format"] for e in entries)))
        return 0
    out_json = os.path.join(ROOT, "papers", "PAPER_INVENTORY.json")
    out_md = os.path.join(ROOT, "papers", "PAPER_CATALOG.md")
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(
            {
                "generated": date.today().isoformat(),
                "generator": "scripts/paper_inventory.py",
                "root": ".",
                "count": len(entries),
                "entries": entries,
            },
            f,
            ensure_ascii=False,
            indent=2,
        )
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(build_catalog(entries))
    print(f"wrote {out_json} ({len(entries)} entries)")
    print(f"wrote {out_md}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
