#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_toe_paper_exports.py — 将 TOE-SYLVA 主论文（中/英文）导出为规范排版的 .docx 与 .pdf

流程：
  1. 生成 Word 参考模板 docs/templates/toe-paper-reference.docx（A4、页边距 2.5cm、
     中文字体、标题样式、页脚页码）；
  2. 预处理 Markdown：剥离 YAML front-matter 与首个 H1，提取标题/作者/日期，
     为图片附加 width=92% 以适配版心；
  3. pandoc → docx（OMML 原生公式）→ python-docx 后处理（核心属性、图注样式）；
  4. pandoc → pdf（xelatex；中文用 ctexart + Noto Serif CJK SC，英文用 article）。

用法：
    python3 scripts/build_toe_paper_exports.py            # 构建全部 4 个导出件
    python3 scripts/build_toe_paper_exports.py --docx     # 只构建 docx
    python3 scripts/build_toe_paper_exports.py --pdf      # 只构建 pdf
"""
from __future__ import annotations

import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEMPLATE_DIR = os.path.join(ROOT, "docs", "templates")
REF_DOCX = os.path.join(TEMPLATE_DIR, "toe-paper-reference.docx")

PAPERS = {
    "cn": {
        "md": os.path.join(ROOT, "papers", "TOE-SYLVA_Master_Academic_CN.md"),
        "out_base": os.path.join(ROOT, "papers", "TOE-SYLVA_Master_Academic_CN"),
        "lang": "zh-CN",
        "subject": "TOE-SYLVA 主统一理论（中文版 v2.1，配图与规范化版）",
        "keywords": "TOE-SYLVA; 万物理论; 计数几何; 全息; 量子纠错; Gromov-Witten; Donaldson-Thomas",
        "author": ["TOE-SYLVA 合作组", "孟 毅"],
    },
    "en": {
        "md": os.path.join(ROOT, "papers", "TOE-SYLVA_Master_Academic.md"),
        "out_base": os.path.join(ROOT, "papers", "TOE-SYLVA_Master_Academic"),
        "lang": "en-US",
        "subject": "TOE-SYLVA Master Unified Theory v2.1 (Illustrated and Normalized Edition)",
        "keywords": "TOE-SYLVA; theory of everything; counting geometry; holography; quantum error correction; Gromov-Witten; Donaldson-Thomas",
        "author": ["TOE-SYLVA Collaboration", "Y. Meng"],
    },
}


def set_eastasia(style, eastasia: str, latin: str | None = None):
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), eastasia)
    if latin:
        rfonts.set(qn("w:ascii"), latin)
        rfonts.set(qn("w:hAnsi"), latin)


def add_page_number_footer(section):
    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0] if footer.paragraphs else footer.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar"); fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve"); instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar"); fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin); run._r.append(instr); run._r.append(fld_end)
    run.font.size = Pt(9)


def build_reference_docx():
    os.makedirs(TEMPLATE_DIR, exist_ok=True)
    raw = subprocess.run(["pandoc", "--print-default-data-file", "reference.docx"], capture_output=True, check=True).stdout
    tmp = os.path.join(TEMPLATE_DIR, "_default_ref.docx")
    with open(tmp, "wb") as f:
        f.write(raw)
    doc = Document(tmp)
    # 页面设置：A4，2.5cm 边距
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.5)
        sec.bottom_margin = Cm(2.5)
        sec.left_margin = Cm(2.5)
        sec.right_margin = Cm(2.5)
        add_page_number_footer(sec)

    styles = doc.styles
    # 正文
    normal = styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10.5)
    normal.font.color.rgb = RGBColor(0x1F, 0x29, 0x37)
    set_eastasia(normal, "宋体", "Times New Roman")
    normal.paragraph_format.line_spacing = 1.35
    normal.paragraph_format.space_after = Pt(4)
    for name in ("Body Text", "First Paragraph", "Compact"):
        try:
            st = styles[name]
            st.font.size = Pt(10.5)
            set_eastasia(st, "宋体", "Times New Roman")
            st.paragraph_format.line_spacing = 1.35
            st.paragraph_format.space_after = Pt(4)
        except KeyError:
            pass
    # 标题
    specs = {
        "Title": (20, "黑体", RGBColor(0x1F, 0x3A, 0x5F)),
        "Heading 1": (16, "黑体", RGBColor(0x1F, 0x3A, 0x5F)),
        "Heading 2": (13.5, "黑体", RGBColor(0x1F, 0x3A, 0x5F)),
        "Heading 3": (11.5, "黑体", RGBColor(0x1F, 0x3A, 0x5F)),
        "Heading 4": (10.5, "黑体", RGBColor(0x1F, 0x3A, 0x5F)),
    }
    for name, (size, ea, color) in specs.items():
        try:
            st = styles[name]
        except KeyError:
            continue
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        set_eastasia(st, ea, "Times New Roman")
        st.paragraph_format.space_before = Pt(12 if name.startswith("Heading") else 0)
        st.paragraph_format.space_after = Pt(6)
    for name in ("Author", "Date", "Subtitle"):
        try:
            st = styles[name]
            st.font.size = Pt(11)
            set_eastasia(st, "宋体", "Times New Roman")
        except KeyError:
            pass
    # 图注
    try:
        cap = styles["Image Caption"]
        cap.font.size = Pt(9.5)
        cap.font.italic = False
        cap.font.color.rgb = RGBColor(0x37, 0x41, 0x51)
        set_eastasia(cap, "宋体", "Times New Roman")
        cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.CENTER
    except KeyError:
        pass
    doc.save(REF_DOCX)
    os.unlink(tmp)
    print("wrote", os.path.relpath(REF_DOCX, ROOT))


def parse_front_matter(text):
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if not m:
        return {}, text
    raw = m.group(1)
    meta = {}
    # 仅提取本脚本需要的标量字段
    for key in ("title", "short_title", "date", "version"):
        mm = re.search(rf"^{key}:\s*(.+)$", raw, re.M)
        if mm:
            meta[key] = mm.group(1).strip().strip('"').strip("'")
    return meta, text[m.end():]


def preprocess(md_path, lang, tmpdir, for_pdf=False):
    text = open(md_path, encoding="utf-8").read()
    meta, body = parse_front_matter(text)
    # 去掉首个 H1（标题由 pandoc 元数据块生成）
    body = re.sub(r"^\s*#\s+.*\n", "", body, count=1)
    if for_pdf:
        # 把「图片 + 图注」改写为 LaTeX figure 环境，保证图与图注不跨页分离
        def repl(m):
            path = m.group(1)
            cap = m.group(2).strip()
            mm = re.match(r"\*\*(图\s*\d+|Fig\.\s*\d+)\*\*[\s　]+(.*)", cap)
            if not mm:
                return m.group(0)
            label, rest = mm.group(1), mm.group(2).strip()
            rest = rest.replace("%", "\\%")
            abs_path = path if os.path.isabs(path) else os.path.join(ROOT, "papers", path)
            return (
                "\\begin{figure}[!htbp]\n\\centering\n"
                f"\\includegraphics[width=0.92\\linewidth]{{{abs_path}}}\\par\n"
                "\\vspace{0.6em}\n"
                "\\begin{minipage}{0.92\\linewidth}\n\\centering\\small\n"
                f"\\textbf{{{label}}}\\quad {rest}\n"
                "\\end{minipage}\n\\end{figure}"
            )
        body = re.sub(r"!\[[^\]]*\]\(([^)]+)\)\n\n(\*\*(?:图|Fig\.)\s*\d+\*\*[^\n]+)", repl, body)
    else:
        # 图片加宽度约束（仅导出用，不改源文件）
        body = re.sub(r"(!\[[^\]]*\]\([^)]+\))", r"\1{width=92%}", body)
    # 图注段落加粗行 → 使用 Image Caption 样式由后处理完成；此处保持原样
    out_md = os.path.join(tmpdir, f"{lang}.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(body)
    meta_yaml = os.path.join(tmpdir, f"{lang}.yaml")
    title = meta.get("title", "")
    author_lines = "\n".join(f"- \"{a}\"" for a in PAPERS[lang]["author"])
    with open(meta_yaml, "w", encoding="utf-8") as f:
        f.write(f'title: "{title}"\n')
        f.write(f"author:\n{author_lines}\n")
        f.write(f'date: "2026-12-25 · v2.1"\n')
        f.write(f'lang: {PAPERS[lang]["lang"]}\n')
    return out_md, meta_yaml, meta


def postprocess_docx(path, lang, meta):
    doc = Document(path)
    cp = doc.core_properties
    cp.title = meta.get("title", "")
    cp.author = "; ".join(PAPERS[lang]["author"])
    cp.subject = PAPERS[lang]["subject"]
    cp.keywords = PAPERS[lang]["keywords"]
    cp.language = PAPERS[lang]["lang"]
    cp.comments = "由 scripts/build_toe_paper_exports.py 从 Markdown 源文件生成；配图见 papers/figures/toe/"
    # 图注段落：以「图 N」/「Fig. N」开头 → Image Caption 样式并居中
    for p in doc.paragraphs:
        t = p.text.strip()
        if re.match(r"^(图\s*\d+|Fig\.\s*\d+)", t) and len(t) < 600:
            try:
                p.style = doc.styles["Image Caption"]
            except KeyError:
                pass
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    doc.save(path)


def build_docx(lang, tmpdir):
    info = PAPERS[lang]
    md, meta_yaml, meta = preprocess(info["md"], lang, tmpdir)
    out = info["out_base"] + ".docx"
    cmd = [
        "pandoc", md, "-f", "markdown+tex_math_dollars+pipe_tables+smart+raw_tex-implicit_figures",
        "-t", "docx", "--reference-doc", REF_DOCX,
        "--metadata-file", meta_yaml,
        "--resource-path", f"{ROOT}:{os.path.join(ROOT, 'papers')}",
        "-o", out,
    ]
    subprocess.run(cmd, check=True, cwd=ROOT)
    postprocess_docx(out, lang, meta)
    print("wrote", os.path.relpath(out, ROOT), f"({os.path.getsize(out)//1024} KB)")


def build_pdf(lang, tmpdir):
    info = PAPERS[lang]
    md, meta_yaml, meta = preprocess(info["md"], lang, tmpdir, for_pdf=True)
    out = info["out_base"] + ".pdf"
    cmd = [
        "pandoc", md, "-f", "markdown+tex_math_dollars+pipe_tables+smart+raw_tex-implicit_figures",
        "--pdf-engine=xelatex", "--metadata-file", meta_yaml,
        "--resource-path", f"{ROOT}:{os.path.join(ROOT, 'papers')}",
        "-V", "geometry:a4paper",
        "-V", "geometry:margin=2.5cm",
        "-V", "fontsize=11pt",
        "-V", "linestretch=1.25",
        "-V", "colorlinks=true",
        "-V", "linkcolor=blue", "-V", "urlcolor=blue", "-V", "citecolor=blue",
        "-V", "graphics=true",
        "-o", out,
    ]
    if lang == "cn":
        cmd += [
            "-V", "documentclass=ctexart",
            "-V", "CJKmainfont=Noto Serif CJK SC",
            "-V", "CJKsansfont=Noto Sans CJK SC",
            "-V", "CJKmonofont=Noto Sans Mono CJK SC",
            "-V", "mainfont=Noto Serif CJK SC",
            "-V", "sansfont=Noto Sans CJK SC",
        ]
    else:
        cmd += ["-V", "documentclass=article", "-V", "mainfont=Noto Serif", "-V", "sansfont=Noto Sans"]
    subprocess.run(cmd, check=True, cwd=ROOT)
    print("wrote", os.path.relpath(out, ROOT), f"({os.path.getsize(out)//1024} KB)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--docx", action="store_true")
    ap.add_argument("--pdf", action="store_true")
    args = ap.parse_args()
    do_docx = args.docx or not (args.docx or args.pdf)
    do_pdf = args.pdf or not (args.docx or args.pdf)
    build_reference_docx()
    tmpdir = tempfile.mkdtemp(prefix="toe_export_")
    try:
        for lang in ("cn", "en"):
            if do_docx:
                build_docx(lang, tmpdir)
            if do_pdf:
                build_pdf(lang, tmpdir)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
