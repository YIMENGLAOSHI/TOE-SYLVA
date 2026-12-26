#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
account_paper_govern.py — 对单个仓库做论文文件规范化与审计

面向 YIMENGLAOSHI 账号下所有仓库的批量治理：
  * Markdown：识别论文类文件，补齐/规范化 YAML front-matter，补 H1，修复表格管道符与 BOM；
  * Word：修复 ZIP CRC，补全 core_properties；
  * PDF：补全 /Title /Author /Subject（仅当仓库允许处理 PDF）；
  * 生成 PAPER_AUDIT.md 审计记录。

只做格式与元数据层面的规范化，不改写科学结论；缺失的正文内容不臆造。

用法：
    python3 scripts/account_paper_govern.py --repo /path/to/repo --repo-name NAME \
        --branch main --pdf --audit
"""
from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
from datetime import date

TOE_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(TOE_ROOT, "scripts"))
import fix_table_pipes as FTP  # noqa: E402
import repair_docx_zip as RDZ  # noqa: E402

EXCLUDE_DIRS = {".git", ".lake", "node_modules", "__pycache__", ".venv", "venv", "dist", "build"}
FM_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n", re.DOTALL)
H1_RE = re.compile(r"^#\s+(.+)$", re.M)
CJK_RE = re.compile(r"[一-鿿]")
ALIASES = {
    "Title-CN": "title", "Title-EN": "title_en", "Author": "author",
    "Affiliation": "affiliation", "Date": "date", "Category": "category",
    "title_cn": "title", "Keywords": "keywords", "Status": "status",
    "Version": "version", "Language": "language", "authors": "author",
    "submission_date": "date", "Affiliations": "affiliation",
}
REQUIRED = ("title", "author", "date", "version", "keywords")
NON_PAPER_BASE = re.compile(
    r"^(readme|readme[_-]|changelog|contributing|license|licence|notice|security|agents|claude|"
    r"index|contents|roadmap|plan|checklist|manifest|inventory|catalog|status|progress|"
    r"handover|session_report|work_record|summary|glossary|faq|todo|tasks|notes|style_guide|"
    r"api_reference|deploy|dockerhub|quick_test|build_guide|design|refactor_plan|project_summary)",
    re.I,
)
PAPER_NAME_RE = re.compile(r"(paper|manuscript|preprint|thesis|article|technical[_-]?report|white[_-]?paper|论文|综述|研究|报告|白皮书|final_report)", re.I)
PAPER_PATH_RE = re.compile(r"(^|/)(papers?|manuscripts?|preprints?|thesis|dissertation)/", re.I)


def sh(cmd, cwd):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def repo_head_date(repo):
    r = sh(["git", "log", "-1", "--format=%cs"], repo)
    d = r.stdout.strip()
    return d if re.match(r"^\d{4}-\d{2}-\d{2}$", d) else date.today().isoformat()


def extract_keywords(body, fallback):
    m = re.search(r"\*\*(?:关键词|Keywords)\s*[:：]?\*\*\s*[:：]?\s*(.+)", body, re.I)
    if not m:
        m = re.search(r"^(?:关键词|Keywords)\s*[:：]\s*(.+)$", body, re.M | re.I)
    if m:
        raw = m.group(1).strip().strip("*").strip()
        parts = [p.strip().strip("。.;；") for p in re.split(r"[；;，,、]", raw) if p.strip()]
        if parts:
            return parts[:8]
    heads = re.findall(r"^#{2,3}\s+(.+)$", body, re.M)
    kws = []
    for h in heads:
        h = re.sub(r"^[0-9０-９一二三四五六七八九十]+[\.、．）\)]\s*", "", h).strip()
        h = re.sub(r"[（(].*?[)）]", "", h).strip("：: ")
        if 2 <= len(h) <= 24 and h not in kws:
            kws.append(h)
        if len(kws) >= 4:
            break
    return kws or [fallback]


def is_paper(rel, text):
    """论文/手稿判定：front-matter 有 title，或 H1 + 摘要 +（关键词或参考文献），或文件名明确为论文。"""
    base = os.path.basename(rel)
    stem = os.path.splitext(base)[0]
    if NON_PAPER_BASE.match(base):
        return False
    if re.search(r"(^|/)(critiques|exports)/", rel.replace(os.sep, "/")):
        return False
    if re.match(r"^(pass\d+|verdict|audit|codebook)\.md$", base, re.I):
        return False
    m = FM_RE.match(text)
    if m and re.search(r"^title\s*:", m.group(1), re.M):
        return True
    head = text[:8000]
    has_h1 = bool(H1_RE.search(text))
    abstract = bool(re.search(r"^\s*#{1,3}\s*(摘\s*要|Abstract)\b", head, re.M | re.I)
                    or re.search(r"(摘\s*要|Abstract)\s*[:：]", head))
    kw = bool(re.search(r"(关键词|Keywords)", head, re.I))
    refs = bool(re.search(r"^#{1,3}\s*(参考文献|References)", text, re.M | re.I))
    if has_h1 and abstract and (kw or refs):
        return True
    if has_h1 and PAPER_NAME_RE.search(stem) and len(text) > 1500 and (abstract or kw):
        return True
    if (not has_h1) and PAPER_NAME_RE.search(stem) and abstract and kw and len(text) > 1500:
        return True
    if has_h1 and PAPER_PATH_RE.search(rel) and len(text) > 1500:
        return True
    return False


def parse_fm(lines):
    keys = []
    for i, line in enumerate(lines):
        mm = re.match(r"^([A-Za-z][\w-]*)\s*:\s*(.*)$", line)
        if mm:
            keys.append((i, mm.group(1), mm.group(2)))
    return keys


def normalize_fm(lines, body, rel, repo_date, repo_name):
    """返回 (new_lines, changed, added_fields)"""
    out, seen, changed = [], set(), False
    for line in lines:
        mm = re.match(r"^([A-Za-z][\w-]*)\s*:\s*(.*)$", line)
        if mm and mm.group(1) in ALIASES:
            k = ALIASES[mm.group(1)]
            if k in seen:
                changed = True
                continue
            out.append(f"{k}: {mm.group(2)}".rstrip())
            seen.add(k)
            changed = True
        else:
            if mm:
                seen.add(mm.group(1))
            out.append(line)
    added = []
    title = guess_title(body, rel)
    defaults = {
        "title": title,
        "author": "TOE-SYLVA",
        "date": repo_date,
        "version": "v1.0",
    }
    for k in ("title", "author", "date", "version"):
        if k not in seen:
            out.append(f'{k}: "{defaults[k]}"')
            added.append(k)
    if "keywords" not in seen:
        kws = extract_keywords(body, repo_name)
        out.append("keywords:")
        out.extend(f'  - "{k}"' for k in kws)
        added.append("keywords")
    if not changed and not added:
        return lines, False, []
    return out, True, added


def guess_title(body, rel):
    h1 = H1_RE.search(body)
    if h1:
        return h1.group(1).strip()
    for line in body.splitlines():
        t = line.strip()
        if not t:
            continue
        if len(t) <= 100 and not t.startswith(("#", ">", "**", "|", "-", "1", "2", "3")) and "。" not in t:
            return t
        break
    return os.path.splitext(os.path.basename(rel))[0].replace("_", " ")


def ensure_h1(body, title):
    """无 H1 时补标题：若正文首行即标题则改为 H1，否则在开头插入。"""
    if H1_RE.search(body):
        return body
    lines = body.splitlines(keepends=True)
    for idx, line in enumerate(lines):
        if not line.strip():
            continue
        if line.strip().lstrip("#").strip() == title:
            lines[idx] = "# " + title + ("\n" if line.endswith("\n") else "")
            return "".join(lines)
        break
    return "# " + title + "\n\n" + body


def new_front_matter(body, rel, repo_date, repo_name):
    title = guess_title(body, rel)
    kws = extract_keywords(body, repo_name)
    lines = [
        "---",
        f'title: "{title}"',
        'author: "TOE-SYLVA"',
        f'date: "{repo_date}"',
        'version: "v1.0"',
        "status: DRAFT",
        "keywords:",
    ] + [f'  - "{k}"' for k in kws] + ["---", ""]
    return "\n".join(lines)


def fix_tables_text(text):
    lines = FTP.join_broken_rows(text.splitlines(keepends=True))
    joined = "".join(lines) != text
    changed = 1 if joined else 0
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?[\s:|-]+\|?\s*$", lines[i + 1]):
            head = FTP.fix_row(lines[i].rstrip("\n"))
            if head != lines[i].rstrip("\n"):
                lines[i] = head + ("\n" if lines[i].endswith("\n") else "")
                changed += 1
            hc = FTP.ncol(head)
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                row = lines[j].rstrip("\n")
                if FTP.ncol(row) != hc:
                    fixed = FTP.fix_row(row, hc)
                    if FTP.ncol(fixed) == hc:
                        lines[j] = fixed + ("\n" if lines[j].endswith("\n") else "")
                        changed += 1
                j += 1
            i = j
        else:
            i += 1
    return "".join(lines), changed


def lint_counts(text):
    body = re.sub(r"```.*?```", "", text, flags=re.S)
    return {
        "E003": body.count("$$") % 2,
        "E004": len(re.findall(r"(?<!\\)\\\(|(?<!\\)\\\[", body)),
    }


def docx_meta(path, rel):
    from docx import Document
    d = Document(path)
    text = "\n".join(p.text for p in d.paragraphs)
    lang = "zh-CN" if len(CJK_RE.findall(text)) > max(20, len(text) * 0.02) else "en-US"
    title = None
    for p in d.paragraphs:
        if p.text.strip():
            title = re.sub(r"^[#*\s]+", "", p.text.strip().splitlines()[0][:120]).strip()
            break
    if not title:
        title = os.path.splitext(os.path.basename(path))[0]
    return d, {"title": title, "author": "TOE-SYLVA", "subject": "TOE-SYLVA 论文文档",
               "keywords": "TOE-SYLVA", "language": lang}


PLACEHOLDERS = {"", "(anonymous)", "(unspecified)", "python-docx", "anonymous", "unknown"}


def process_docx(repo, changes):
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in sorted(filenames):
            if not fn.lower().endswith(".docx"):
                continue
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, repo).replace(os.sep, "/")
            try:
                if RDZ.fix_file(path):
                    changes["docx_repaired"] += 1
                    changes["detail"].append(f"docx CRC 修复: {rel}")
                d, defaults = docx_meta(path, rel)
                cp = d.core_properties
                todo = {k: v for k, v in defaults.items() if (getattr(cp, k) or "").strip() in PLACEHOLDERS}
                if todo:
                    for k, v in todo.items():
                        setattr(cp, k, v)
                    d.save(path)
                    changes["docx_meta"] += 1
                    changes["detail"].append(f"docx 元数据补全: {rel} ({', '.join(todo)})")
            except Exception as exc:  # noqa: BLE001
                changes["detail"].append(f"docx 跳过: {rel} ({exc})")


def process_pdf(repo, changes):
    import pikepdf
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in sorted(filenames):
            if not fn.lower().endswith(".pdf"):
                continue
            path = os.path.join(dirpath, fn)
            rel = os.path.relpath(path, repo).replace(os.sep, "/")
            try:
                with pikepdf.open(path, allow_overwriting_input=True) as pdf:
                    di = pdf.docinfo
                    title = str(di.get("/Title", "") or "").strip()
                    author = str(di.get("/Author", "") or "").strip()
                    subject = str(di.get("/Subject", "") or "").strip()
                    todo = {}
                    if title in PLACEHOLDERS:
                        todo["/Title"] = os.path.splitext(fn)[0].replace("_", " ")
                    if author in PLACEHOLDERS:
                        todo["/Author"] = "TOE-SYLVA"
                    if subject in PLACEHOLDERS:
                        todo["/Subject"] = "TOE-SYLVA 论文文档"
                    if todo:
                        for k, v in todo.items():
                            di[k] = v
                        pdf.save(path)
                        changes["pdf_meta"] += 1
                        changes["detail"].append(f"pdf 元数据补全: {rel}")
            except Exception as exc:  # noqa: BLE001
                changes["detail"].append(f"pdf 跳过: {rel} ({exc})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--repo-name", required=True)
    ap.add_argument("--branch", default="main")
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    repo = os.path.abspath(args.repo)
    repo_date = repo_head_date(repo)
    changes = {"md_total": 0, "papers": 0, "fm_added": 0, "fm_normalized": 0,
               "tables": 0, "bom": 0, "h1_added": 0, "docx_repaired": 0,
               "docx_meta": 0, "pdf_meta": 0, "detail": [], "paper_list": [],
               "issues": {"E003": 0, "E004": 0}}
    md_paths, docx_n, pdf_n = [], 0, 0
    for dirpath, dirnames, filenames in os.walk(repo):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in sorted(filenames):
            rel = os.path.relpath(os.path.join(dirpath, fn), repo).replace(os.sep, "/")
            if fn.lower().endswith(".md"):
                md_paths.append((rel, os.path.join(dirpath, fn)))
            elif fn.lower().endswith(".docx"):
                docx_n += 1
            elif fn.lower().endswith(".pdf"):
                pdf_n += 1
    for rel, path in md_paths:
        raw = open(path, encoding="utf-8", errors="replace").read()
        text = raw.lstrip("﻿")
        if text != raw:
            changes["bom"] += 1
        changes["md_total"] += 1
        paper = is_paper(rel, text)
        if paper:
            changes["papers"] += 1
            m = FM_RE.match(text)
            if m:
                lines, body = m.group(1).splitlines(), text[m.end():]
                new_lines, ch, added = normalize_fm(lines, body, rel, repo_date, args.repo_name)
                if ch:
                    text = "---\n" + "\n".join(new_lines) + "\n---\n" + body
                    changes["fm_normalized"] += 1
                    changes["detail"].append(f"front-matter 规范化: {rel} (补 {','.join(added) or '别名'})")
                if not H1_RE.search(body):
                    h1 = next((l for l in new_lines if l.startswith("title:")), "")
                    title = h1.split(":", 1)[1].strip().strip('"\'') if h1 else os.path.splitext(os.path.basename(rel))[0]
                    body = ensure_h1(body, title)
                    text = "---\n" + "\n".join(new_lines) + "\n---\n" + body
                    changes["h1_added"] += 1
            else:
                fm = new_front_matter(text, rel, repo_date, args.repo_name)
                if not H1_RE.search(text):
                    title = re.search(r'^title:\s*"(.+)"', fm, re.M).group(1)
                    text = fm + ensure_h1(text, title)
                    changes["h1_added"] += 1
                else:
                    text = fm + text
                changes["fm_added"] += 1
                changes["detail"].append(f"front-matter 新增: {rel}")
            changes["paper_list"].append(rel)
        # 所有 md 都做表格修复
        fixed, ntab = fix_tables_text(text)
        if ntab:
            text = fixed
            changes["tables"] += ntab
            changes["detail"].append(f"表格修复: {rel} ({ntab} 处)")
        if paper:
            lc = lint_counts(text)
            changes["issues"]["E003"] += lc["E003"]
            changes["issues"]["E004"] += lc["E004"]
        if text != raw:
            if not args.dry_run:
                open(path, "w", encoding="utf-8").write(text)
            if args.verbose:
                print("MOD", rel)
    process_docx(repo, changes) if not args.dry_run else None
    if args.pdf:
        process_pdf(repo, changes) if not args.dry_run else None
    changed = any(changes[k] for k in ("fm_added", "fm_normalized", "tables", "bom", "h1_added",
                                       "docx_repaired", "docx_meta", "pdf_meta"))
    if args.audit and (changes["papers"] or docx_n or pdf_n) and not args.dry_run:
        lines = [
            "# 论文文件规范审计（自动生成）",
            "",
            f"> 生成日期：{date.today().isoformat()} · 仓库：`{args.repo_name}` · 规范：TOE-SYLVA `docs/PAPER_STANDARDS.md`",
            ">",
            "> 本文件由 `scripts/account_paper_govern.py` 生成；只记录格式与元数据层面的规范化，不改写科学结论。",
            "",
            "## 总览",
            "",
            f"- Markdown 文件：**{changes['md_total']}** 个，其中论文类 **{changes['papers']}** 个",
            f"- Word 文件：**{docx_n}** 个 · PDF 文件：**{pdf_n}** 个",
            f"- 本轮改动：front-matter 新增 **{changes['fm_added']}**、规范化 **{changes['fm_normalized']}**、补 H1 **{changes['h1_added']}**、表格修复 **{changes['tables']}** 处、BOM 清理 **{changes['bom']}**、docx CRC 修复 **{changes['docx_repaired']}**、docx 元数据 **{changes['docx_meta']}**、pdf 元数据 **{changes['pdf_meta']}**",
            f"- 剩余提示：`$$` 未闭合 **{changes['issues']['E003']}** 个文件、禁用定界符 **{changes['issues']['E004']}** 处（未自动修改，待人工复核）",
            "",
            "## 论文类文件",
            "",
            "| 文件 | 处理 |",
            "|---|---|",
        ]
        for p in sorted(changes["paper_list"]):
            lines.append(f"| `{p}` | 已检查 |")
        lines += ["", "## 改动明细", ""]
        if changes["detail"]:
            lines += [f"- {d}" for d in changes["detail"]]
        else:
            lines.append("- 无")
        lines.append("")
        if not args.dry_run:
            open(os.path.join(repo, "PAPER_AUDIT.md"), "w", encoding="utf-8").write("\n".join(lines))
        changes["audit"] = True
    print(f"[{args.repo_name}] md={changes['md_total']} papers={changes['papers']} fm_add={changes['fm_added']} "
          f"fm_norm={changes['fm_normalized']} h1={changes['h1_added']} tables={changes['tables']} bom={changes['bom']} "
          f"docx_fix={changes['docx_repaired']} docx_meta={changes['docx_meta']} pdf_meta={changes['pdf_meta']} changed={changed}")
    return 0 if not changed else 1


if __name__ == "__main__":
    sys.exit(main())
