#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
normalize_paper_metadata.py — 补全论文文件（.docx / .pdf）的文档元数据

规范依据：docs/PAPER_STANDARDS.md §8
  * Word：core_properties.title / author / subject / keywords / language 必填
  * PDF ：/Title /Author /Subject 必填

只补缺失或占位值（如 'python-docx'、'(anonymous)'），不改正文内容。
用法：
    python3 scripts/normalize_paper_metadata.py --check   # 只报告
    python3 scripts/normalize_paper_metadata.py --fix     # 写入
"""
from __future__ import annotations

import argparse
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXCLUDE_DIRS = {".git", ".lake", "node_modules", "__pycache__"}
CJK_RE = re.compile(r"[一-鿿]")
PLACEHOLDERS = {"", "(anonymous)", "(unspecified)", "python-docx", "anonymous", "unknown"}

# PDF 标题映射（人工从首页文本核对）
PDF_META = {
    "academic/SYLVA_Paper_arXiv_COMPLETE.pdf": {
        "title": "Emergent Fine-Structure Constant from Causal Network Dynamics: A Topological Field Theory Approach",
        "author": "SYLVA Research Group",
        "subject": "TOE-SYLVA arXiv preprint",
    },
    "sylva_formalization/SylvaFormalization/arxiv_submission/main.pdf": {
        "title": "Emergent Fine-Structure Constant from Causal Network Dynamics: A Topological Field Theory Approach",
        "author": "TOE-SYLVA Project",
        "subject": "TOE-SYLVA arXiv submission",
    },
    "framework/paper/main.pdf": {
        "title": "Axiom Governance for an AI-Generated Formal Library: Taxonomy, Redemption, Three-Caliber Reconciliation, and Honest Proof-Rate Metrics",
        "author": "TOE-SYLVA Formalization Governance Group",
        "subject": "Journal of Automated Reasoning submission draft (D4)",
    },
    "papers/room_temp_sc/magazine/Sylva_Magazine_Complete.pdf": {
        "title": "Sylva Magazine — Complete Edition (Room-Temperature Superconductivity)",
        "author": "SYLVA Research Group", "subject": "室温超导专题杂志",
    },
    "papers/room_temp_sc/magazine/Sylva_Magazine_Full.pdf": {
        "title": "Sylva Magazine — Full Edition (Room-Temperature Superconductivity)",
        "author": "SYLVA Research Group", "subject": "室温超导专题杂志",
    },
    "papers/room_temp_sc/magazine/Sylva_Magazine_RoomTempSC.pdf": {
        "title": "Sylva Magazine — Room-Temperature Superconductivity",
        "author": "SYLVA Research Group", "subject": "室温超导专题杂志",
    },
    "papers/room_temp_sc/magazine/Sylva_Magazine_Volume1.pdf": {
        "title": "Sylva Magazine — Volume 1", "author": "SYLVA Research Group", "subject": "室温超导专题杂志",
    },
    "papers/room_temp_sc/magazine/Sylva_Magazine_Volume2.pdf": {
        "title": "Sylva Magazine — Volume 2", "author": "SYLVA Research Group", "subject": "室温超导专题杂志",
    },
    "papers/room_temp_sc/magazine/Sylva_Magazine_Volume3.pdf": {
        "title": "Sylva Magazine — Volume 3", "author": "SYLVA Research Group", "subject": "室温超导专题杂志",
    },
}


def docx_files():
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in filenames:
            if fn.lower().endswith(".docx"):
                yield os.path.join(dirpath, fn)


def docx_defaults(path):
    from docx import Document
    d = Document(path)
    rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
    text = "\n".join(p.text for p in d.paragraphs)
    lang = "zh-CN" if len(CJK_RE.findall(text)) > max(20, len(text) * 0.02) else "en-US"
    title = None
    for p in d.paragraphs:
        if p.text.strip():
            title = p.text.strip().splitlines()[0][:120]
            title = re.sub(r"^[#*\s]+", "", title).strip()
            break
    if not title:
        title = os.path.splitext(os.path.basename(path))[0]
    if rel.startswith("papers/地球物理学_综述/textbook/"):
        subject, kw = "TOE-SYLVA 地球物理学教材", "TOE-SYLVA; 地球物理学; 教材"
    elif rel.startswith("papers/room_temp_sc/"):
        subject, kw = "TOE-SYLVA 室温超导专题", "TOE-SYLVA; 室温超导; 手册"
    elif rel.startswith("papers/topo_quantum_internet/"):
        subject, kw = "TOE-SYLVA 拓扑量子互联网专题", "TOE-SYLVA; 拓扑材料; 量子互联网"
    elif "形式化" in rel or "sorry" in rel.lower():
        subject, kw = "TOE-SYLVA 形式化治理审计", "TOE-SYLVA; Lean 4; 形式化; 公理审计"
    elif "CORE_OPEN_PROBLEMS" in rel:
        subject, kw = "TOE-SYLVA 核心开放问题审计", "TOE-SYLVA; 开放问题; 证据裁决"
    else:
        subject, kw = "TOE-SYLVA 论文文档", "TOE-SYLVA; 数学物理"
    return d, {"title": title, "author": "TOE-SYLVA", "subject": subject, "keywords": kw, "language": lang}


def process_docx(fix):
    changes = []
    for path in sorted(docx_files()):
        rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
        try:
            d, defaults = docx_defaults(path)
        except Exception as exc:  # noqa: BLE001
            print(f"[SKIP] {rel}: {exc}")
            continue
        cp = d.core_properties
        cur = {
            "title": (cp.title or "").strip(),
            "author": (cp.author or "").strip(),
            "subject": (cp.subject or "").strip(),
            "keywords": (cp.keywords or "").strip(),
            "language": (cp.language or "").strip(),
        }
        todo = {}
        for k, v in defaults.items():
            if cur.get(k, "") in PLACEHOLDERS:
                todo[k] = v
        if todo:
            changes.append((rel, todo))
            print(f"[{'FIX' if fix else 'TODO'}] {rel}: {', '.join(f'{k}={v[:50]}' for k, v in todo.items())}")
            if fix:
                for k, v in todo.items():
                    setattr(cp, k, v)
                d.save(path)
        else:
            print(f"[OK  ] {rel}")
    return changes


def process_pdf(fix):
    import pikepdf
    for rel, meta in PDF_META.items():
        path = os.path.join(ROOT, rel)
        if not os.path.exists(path):
            continue
        with pikepdf.open(path, allow_overwriting_input=True) as pdf:
            docinfo = pdf.docinfo
            cur_title = str(docinfo.get("/Title", "") or "").strip()
            need = cur_title in PLACEHOLDERS
            if not need:
                print(f"[OK  ] {rel}")
                continue
            print(f"[{'FIX' if fix else 'TODO'}] {rel}: title -> {meta['title'][:60]}")
            if fix:
                docinfo["/Title"] = meta["title"]
                docinfo["/Author"] = meta["author"]
                docinfo["/Subject"] = meta.get("subject", "")
                pdf.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fix", action="store_true")
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    process_docx(args.fix)
    process_pdf(args.fix)
    return 0


if __name__ == "__main__":
    sys.exit(main())
