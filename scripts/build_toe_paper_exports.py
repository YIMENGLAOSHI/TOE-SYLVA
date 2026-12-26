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
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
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
        "subject": "TOE-SYLVA 主统一理论（中文版 v2.4，引用信息与复现指南增补版）",
        "keywords": "TOE-SYLVA; 万物理论; 计数几何; 全息; 量子纠错; Gromov-Witten; Donaldson-Thomas",
        "author": ["TOE-SYLVA 合作组", "孟 毅"],
    },
    "en": {
        "md": os.path.join(ROOT, "papers", "TOE-SYLVA_Master_Academic.md"),
        "out_base": os.path.join(ROOT, "papers", "TOE-SYLVA_Master_Academic"),
        "lang": "en-US",
        "subject": "TOE-SYLVA Master Unified Theory v2.4 (Edition with Citation Info and Reproduction Guide)",
        "keywords": "TOE-SYLVA; theory of everything; counting geometry; holography; quantum error correction; Gromov-Witten; Donaldson-Thomas",
        "author": ["TOE-SYLVA Collaboration", "Y. Meng"],
    },
}


COVER = {
    "cn": {
        "main": "TOE-SYLVA",
        "sub": "纠缠几何对偶、计数几何与全息时空的统一框架",
        "sub_other": "A Unified Framework for Entanglement-Geometry Duality, Counting Geometry, and Holographic Spacetime",
        "authors": "TOE-SYLVA 合作组　·　孟 毅",
        "affil": "Sylva 量子智能有限公司 / 中国北京　·　清华大学物理系",
        "edition": "引用信息与复现指南增补版 v2.4",
        "date": "2026-12-25",
        "doi": "DOI: 10.5281/zenodo.24777434",
        "arxiv": "arXiv: gr-qc/submit/61849 · quant-ph/submit/61850",
        "license": "许可协议：CC BY 4.0",
        "toc": "目录",
    },
    "en": {
        "main": "TOE-SYLVA",
        "sub": "A Unified Framework for Entanglement-Geometry Duality, Counting Geometry, and Holographic Spacetime",
        "sub_other": "纠缠几何对偶、计数几何与全息时空的统一框架",
        "authors": "TOE-SYLVA Collaboration　·　Y. Meng",
        "affil": "Sylva Quantum Intelligence Ltd. / Beijing, China　·　Department of Physics, Tsinghua University",
        "edition": "Edition with Citation Info and Reproduction Guide v2.4",
        "date": "2026-12-25",
        "doi": "DOI: 10.5281/zenodo.24777434",
        "arxiv": "arXiv: gr-qc/submit/61849 · quant-ph/submit/61850",
        "license": "License: CC BY 4.0",
        "toc": "Contents",
    },
}


def tex_escape(text: str) -> str:
    repl = {
        "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
        "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
        "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    }
    return "".join(repl.get(ch, ch) for ch in text)


def cover_latex(lang: str) -> str:
    c = COVER[lang]
    return (
        "\\begin{titlepage}\n"
        "\\thispagestyle{empty}\n"
        "\\centering\n"
        "\\vspace*{1.6cm}\n"
        "{\\color{navy}\\rule{\\linewidth}{1.4pt}}\\\\[0.9cm]\n"
        "{\\fontsize{38}{44}\\selectfont\\bfseries TOE-SYLVA\\par}\n"
        "\\vspace{0.65cm}\n"
        f"{{\\fontsize{{19}}{{26}}\\selectfont\\bfseries {tex_escape(c['sub'])}\\par}}\n"
        "\\vspace{0.45cm}\n"
        f"{{\\normalsize\\itshape\\color{{slate}} {tex_escape(c['sub_other'])}\\par}}\n"
        "\\vspace{0.9cm}\n"
        "{\\color{navy}\\rule{0.55\\linewidth}{0.7pt}}\\\\[1.1cm]\n"
        f"{{\\large {tex_escape(c['authors'])}\\par}}\n"
        "\\vspace{0.35cm}\n"
        f"{{\\small\\color{{slate}} {tex_escape(c['affil'])}\\par}}\n"
        "\\vspace{1.4cm}\n"
        f"{{\\large\\bfseries {tex_escape(c['edition'])}\\par}}\n"
        "\\vspace{0.25cm}\n"
        f"{{\\normalsize {tex_escape(c['date'])}\\par}}\n"
        "\\vfill\n"
        f"{{\\small {tex_escape(c['doi'])}\\quad·\\quad {tex_escape(c['arxiv'])}\\par}}\n"
        f"{{\\small {tex_escape(c['license'])}\\par}}\n"
        "\\vspace{0.8cm}\n"
        "\\end{titlepage}\n\n"
        "\\pagestyle{plain}\n\n"
        "\\tableofcontents\n\n"
        "\\newpage\n\n"
    )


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
    for key in ("title", "short_title", "date", "version", "doi", "license", "status"):
        mm = re.search(rf"^{key}:\s*(.+)$", raw, re.M)
        if mm:
            meta[key] = mm.group(1).strip().strip('"').strip("'")
    return meta, text[m.end():]


def preprocess(md_path, lang, tmpdir, for_pdf=False):
    text = open(md_path, encoding="utf-8").read()
    meta, body = parse_front_matter(text)
    # 去掉首个 H1（标题由封面与元数据生成）
    body = re.sub(r"^\s*#\s+.*\n", "", body, count=1)
    if for_pdf:
        # 封面 + 目录（LaTeX 原生，保证目录页码正确）
        body = cover_latex(lang) + body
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
                "\\begin{figure}[H]\n\\centering\n"
                f"\\includegraphics[width=0.50\\linewidth]{{{abs_path}}}\\par\n"
                "\\vspace{0.6em}\n"
                "\\begin{minipage}{0.62\\linewidth}\n\\centering\\small\n"
                f"\\textbf{{{label}}}\\quad {rest}\n"
                "\\end{minipage}\n\\end{figure}"
            )
        body = re.sub(r"!\[[^\]]*\]\(([^)]+)\)\n\n(\*\*(?:图|Fig\.)\s*\d+\*\*[^\n]+)", repl, body)
    else:
        # 图片加宽度约束（仅导出用，不改源文件）
        body = re.sub(r"(!\[[^\]]*\]\([^)]+\))", r"\1{width=68%}", body)
    out_md = os.path.join(tmpdir, f"{lang}.md")
    with open(out_md, "w", encoding="utf-8") as f:
        f.write(body)
    meta_yaml = os.path.join(tmpdir, f"{lang}.yaml")
    if for_pdf:
        # 封面与目录由 LaTeX 原生生成；这里只提供 PDF 元数据与版式设置
        c = COVER[lang]
        pdf_title = f"{c['main']}: {c['sub']}" if lang == "en" else f"{c['main']}：{c['sub']}"
        pdf_author = c["authors"].replace("　", " ")
        with open(meta_yaml, "w", encoding="utf-8") as f:
            f.write(f"lang: {PAPERS[lang]['lang']}\n")
            f.write("header-includes: |\n")
            f.write("  \\usepackage{xcolor}\n")
            f.write("  \\definecolor{navy}{HTML}{1F3A5F}\n")
            f.write("  \\definecolor{slate}{HTML}{374151}\n")
            f.write("  \\usepackage{float}\n")
            if lang == "en":
                f.write("  \\usepackage{xeCJK}\n")
                f.write("  \\setCJKmainfont{Noto Serif CJK SC}\n")
            f.write("  \\usepackage{hyperref}\n")
            f.write(f"  \\hypersetup{{pdftitle={{{tex_escape(pdf_title)}}},pdfauthor={{{tex_escape(pdf_author)}}},pdfsubject={{{tex_escape(PAPERS[lang]['subject'])}}},pdfkeywords={{{tex_escape(PAPERS[lang]['keywords'])}}}}}\n")
            f.write("  \\setcounter{tocdepth}{2}\n")
            f.write("  \\setlength{\\intextsep}{2pt}\n")
            f.write("  \\setlength{\\textfloatsep}{2pt}\n")
    else:
        # docx：封面与目录在 postprocess 中生成，这里只写语言
        with open(meta_yaml, "w", encoding="utf-8") as f:
            f.write(f"lang: {PAPERS[lang]['lang']}\n")
    return out_md, meta_yaml, meta



def add_bottom_border(paragraph, color="1F3A5F", sz=12):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), str(sz))
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), color)
    pBdr.append(bottom)
    pPr.append(pBdr)


def add_cover_and_toc(doc, lang):
    c = COVER[lang]
    first = doc.paragraphs[0]

    def para(text, size=11, bold=False, italic=False, color=None, align=WD_ALIGN_PARAGRAPH.CENTER,
             before=0, after=0):
        p = first.insert_paragraph_before()
        p.alignment = align
        run = p.add_run(text)
        run.font.size = Pt(size)
        run.bold = bold
        run.italic = italic
        if color is not None:
            run.font.color.rgb = color
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        return p

    navy = RGBColor(0x1F, 0x3A, 0x5F)
    slate = RGBColor(0x37, 0x41, 0x51)
    para("TOE-SYLVA", size=34, bold=True, color=navy, before=96, after=8)
    para(c["sub"], size=17, bold=True, color=navy, after=4)
    para(c["sub_other"], size=10.5, italic=True, color=slate, after=14)
    rule = para("", size=2, before=0, after=0)
    add_bottom_border(rule, "1F3A5F", 14)
    para(c["authors"], size=12, before=30, after=3)
    para(c["affil"], size=9.5, color=slate, after=0)
    para(c["edition"], size=12, bold=True, color=navy, before=40, after=3)
    para(c["date"], size=10.5, after=0)
    para(c["doi"], size=9.5, color=slate, before=46, after=1)
    para(c["arxiv"], size=9.5, color=slate, after=1)
    para(c["license"], size=9.5, color=slate, after=0)

    # 分页 → 目录 → 分页
    pb = first.insert_paragraph_before()
    pb.add_run().add_break(WD_BREAK.PAGE)
    para(c["toc"], size=18, bold=True, color=navy, before=6, after=14)

    toc_p = first.insert_paragraph_before()
    toc_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = toc_p.add_run(); f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); f1.set(qn("w:dirty"), "true"); r1._r.append(f1)
    r2 = toc_p.add_run(); it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = 'TOC \\o "1-2" \\h \\z \\u'; r2._r.append(it)
    r3 = toc_p.add_run(); f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate"); r3._r.append(f2)
    r4 = toc_p.add_run("（在 Word 中右键选择“更新域”以生成目录）" if lang == "cn" else "(Right-click and choose Update Field to build the table of contents)")
    r4.font.size = Pt(10)
    r4.font.color.rgb = slate
    r5 = toc_p.add_run(); f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end"); r5._r.append(f3)

    pb2 = first.insert_paragraph_before()
    pb2.add_run().add_break(WD_BREAK.PAGE)


def postprocess_docx(path, lang, meta):
    doc = Document(path)
    cp = doc.core_properties
    cp.title = meta.get("title", "")
    cp.author = "; ".join(PAPERS[lang]["author"])
    cp.subject = PAPERS[lang]["subject"]
    cp.keywords = PAPERS[lang]["keywords"]
    cp.language = PAPERS[lang]["lang"]
    cp.comments = "由 scripts/build_toe_paper_exports.py 从 Markdown 源文件生成；配图见 papers/figures/toe/"
    add_cover_and_toc(doc, lang)
    # 打开 Word 时提示更新目录域
    try:
        settings = doc.settings.element
        upd = OxmlElement("w:updateFields")
        upd.set(qn("w:val"), "true")
        settings.append(upd)
    except Exception:
        pass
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
    tex = os.path.join(tmpdir, f"{lang}.tex")
    cmd = [
        "pandoc", md, "-f", "markdown+tex_math_dollars+pipe_tables+smart+raw_tex-implicit_figures",
        "--metadata-file", meta_yaml,
        "--resource-path", f"{ROOT}:{os.path.join(ROOT, 'papers')}",
        "-V", "geometry:a4paper",
        "-V", "geometry:margin=2.5cm",
        "-V", "fontsize=11pt",
        "-V", "linestretch=1.25",
        "-V", "colorlinks=true",
        "-V", "linkcolor=black", "-V", "urlcolor=blue", "-V", "citecolor=blue",
        "-V", "graphics=true",
        "-s", "-o", tex,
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
    # 编译两次，保证目录页码与交叉引用正确
    for _ in range(2):
        r = subprocess.run(
            ["xelatex", "-interaction=nonstopmode", "-halt-on-error", f"-output-directory={tmpdir}", tex],
            cwd=tmpdir, capture_output=True, text=True,
        )
        if r.returncode != 0:
            sys.stderr.write(r.stdout[-4000:] + "\n" + r.stderr[-2000:])
            raise subprocess.CalledProcessError(r.returncode, r.args)
    shutil.copyfile(os.path.join(tmpdir, f"{lang}.pdf"), out)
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
