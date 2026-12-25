# TOE-SYLVA 论文文件规范（Paper Standards v1.0）

> 生效日期：2026-12-25
> 适用范围：本仓库 `papers/`、`sylva_papers/`、`academic/`、`releases/doc/`、`framework/paper/` 及 arXiv 投稿目录下的全部 `.md` / `.docx` / `.pdf` / `.tex` 论文类文件。
> 配套工具：`scripts/paper_inventory.py`（编目与体检）、`scripts/paper_lint.py`（规范检查）、`scripts/normalize_frontmatter.py`（front-matter 规范化）、`scripts/fix_table_pipes.py`（表格管道符修复）、`scripts/repair_docx_zip.py`（Word 压缩包修复）、`scripts/account_paper_govern.py`（跨仓库论文治理与审计，见 `docs/PAPER_ACCOUNT_AUDIT_2026-12-25.md`）。
> 上位规则：`AGENTS.md`（公理纪律、禁 sorry、禁假大空陈述、实证交付规则）优先于本规范。

---

## 1. 文件命名

| 类型 | 规则 | 示例 |
|---|---|---|
| 主论文（Markdown） | `TOE-SYLVA_<主题>_v<主>.<次>.md` | `TOE-SYLVA_Master_Academic.md` |
| 中文版 | 同名加 `_CN` 后缀 | `TOE-SYLVA_Master_Academic_CN.md` |
| 专题论文 | `TOE-SYLVA_Theory_<主题>.md` | `TOE-SYLVA_Theory_SYK_cMERA_Global.md` |
| 综述 | `<主题>_综述.md` | `拓扑缺陷与孤子_综述.md` |
| 导出版 | 与源文件同目录同名，扩展名 `.docx` / `.pdf` | `TOE-SYLVA_Master_Academic_CN.docx` |

规则：
1. 文件名不使用空格；中文文件名允许，但同一系列应统一语言。
2. 版本号只出现在文件名中表示**不兼容的大版本**；小版本写入 front-matter 的 `version` 字段与版本历史表。
3. 已被取代的版本保留原文件，并在 front-matter `status: DEPRECATED` 与正文首段注明取代者。

---

## 2. YAML Front-matter（Markdown 必备）

每篇论文级 Markdown 文件必须以 YAML front-matter 开头，字段如下（`*` 为必备）：

```yaml
---
title: "TOE-SYLVA：纠缠几何对偶、计数几何与全息时空的统一框架"   # *
short_title: "TOE-SYLVA 主统一理论（中文版）"
author:
  - name: "TOE-SYLVA 合作组"
    affiliation: "Sylva 量子智能有限公司 / 中国北京"
    email: "toe-sylva@quantum.ai"
date: "2026-07-30"            # 版本日期
version: "v2.0 — 计数几何增强版"
status: CANONICAL             # CANONICAL | DRAFT | DEPRECATED | REFERENCE
doi: "10.5281/zenodo.24777434"
arxiv:
  - "gr-qc/submit/61849"
keywords: ["纠缠几何对偶", "AdS/CFT 对偶", "Gromov-Witten 不变量"]
pacs: ["04.70.Dy", "11.25.Tq"]
msc: ["83E30", "14N35"]
language: "zh-CN"             # zh-CN | en
license: "CC BY 4.0"
---
```

字段约定：
- `status` 必须与 `papers/README.md` 的登记一致；未登记的新论文默认 `DRAFT`。
- `doi` / `arxiv` 无则省略，不填占位符。
- 声称级别（THEOREM / CLAIM / CONJECTURE）不在 front-matter 中提升；正文措辞强度以 `framework/proof_status.md` 登记为准（AGENTS.md §三）。

---

## 3. 正文结构

论文级 Markdown 的章节顺序固定为：

1. `# <标题>`（与 front-matter `title` 一致；允许中英文标题并列时另起一行斜体）
2. `> **摘要**` 引用块，200–400 字；末行 `> **关键词**：…`
3. `## 目录`（可选；长文必备，使用锚点链接）
4. 编号正文：`## 第一章 引言` / `## 1. Introduction`，小节 `### 1.1 …`
5. `## 结论`（或 `## 讨论与展望`）
6. `## 致谢`
7. `## 数据可用性声明`
8. `## 配套论文交叉引用`（可选）
9. `## 利益冲突声明`
10. `## 版本历史`（表格：版本 / 日期 / 变更内容）
11. `## 参考文献`
12. `## 附录 A：…`（可选）

交叉引用统一写作：式 `(6.13)`、图 `图 1` / `Fig. 1`、表 `表 1` / `Table 1`、节 `§2.3`。

---

## 4. 公式

- 行内公式：`$...$`；独立公式：`$$...$$`（独占段落）。
- **禁止** `\(...\)` 与 `\[...\]`（GitHub 不渲染，见 `TYPESETTING_AUDIT.md` §1）。
- 带编号公式在 `$$` 内末尾使用 `\tag{x.y}`；编号按章连续。
- 表格内数学中的竖线使用 `\vert`，避免破坏表格（见 `TYPESETTING_AUDIT.md` §6.1）。

---

## 5. 图（Figures）

1. **目录**：论文配图统一放在 `papers/figures/<论文短名>/`，例如 `papers/figures/toe/`。
2. **文件名**：`fig<序号>_<英文短名>.png`（中文版 `_cn.png` 可选），例如 `fig1_framework_cn.png`。
3. **规格**：PNG，≥ 200 dpi（默认 300 dpi），宽度 1600–2600 px；白底；中文字体使用 `Noto Sans CJK SC`，英文字体使用 `DejaVu Sans`。
4. **生成脚本**：每张图必须可由 `scripts/generate_toe_figures.py`（或同目录 `gen_*.py`）重新生成；脚本头部注明数据来源与公式编号。
5. **嵌入语法**：

```markdown
![图 1 TOE-SYLVA 统一框架分层示意](figures/toe/fig1_framework_cn.png)

**图 1**　TOE-SYLVA 统一框架的三维分层结构：从形式化底座到主方程。
```

6. **图注**：`**图 N**　标题。说明（数据来源/公式编号/方法）。` 图注置于图后，图内不重复放长段文字。
7. **三维图**：使用 matplotlib `mplot3d` 或等效工具生成，视角固定（`elev`/`azim` 写入脚本），并保证关键结构在静态图中可读。
8. **诚实标注**：示意图须在图注写明“示意图 / schematic”，数值图须写明数据来源；不得用示意图暗示未经登记的证明。

---

## 6. 表（Tables）

- 使用 GitHub 管道表格；表头与分隔行齐全，每行列数一致。
- 表题置于表前：`**表 N**　标题`。
- 单元格内不得出现裸 `|`；数学竖线用 `\vert` 或 `\|`。
- 数值须注明单位与不确定度。

---

## 7. 参考文献

- 正文用 `[n]` 顺序编号，文末列表与编号一一对应。
- 条目格式：作者. 标题. 期刊 卷, 页 (年). DOI / arXiv。
- 新增引用必须核验可访问（AGENTS.md §六）；无法核验的条目标注 `[待核验]` 而非删除。

---

## 8. Word 与 PDF 导出

| 格式 | 要求 |
|---|---|
| `.docx` | 由 Markdown 经 `pandoc` 导出；`docx` 核心属性 `title` / `author` / `subject` / `keywords` 必须填写；标题层级使用 Word 内置 Heading 1–3 样式；图片嵌入而非外链；正式论文须含封面与目录（目录域打开时更新）。 |
| `.pdf` | 由同一 Markdown 经 `xelatex`（`ctex`）或 LibreOffice 导出；PDF 元数据 `Title` / `Author` / `Subject` 必填；中文字体嵌入（Noto Serif/Sans CJK SC）。 |
| 一致性 | 同一论文的 md / docx / pdf 三版正文、图号、表号、公式编号必须一致；导出后以 `paper_lint.py` 复核。 |

Word 压缩包若出现 `Bad CRC-32 for file 'word/footnotes.xml'` 类损坏，用 `python3 scripts/repair_docx_zip.py --fix` 重建条目 CRC，不改变文档内容。

---

## 9. 状态与诚实纪律

| 状态 | 含义 | 允许的措辞 |
|---|---|---|
| `CANONICAL` | 经审计的规范版本 | 可陈述“本文建立/给出”；定理级结论须与 `proof_status.md` 一致 |
| `DRAFT` | 工作草稿 | 使用“我们提出/推测/待验证” |
| `DEPRECATED` | 被取代 | 首段注明取代文件 |
| `REFERENCE` | 合并版/参考 | 注明“仅供参考，以 CANONICAL 为准” |

- 禁止把 CLAIM 级声明写成“已证明/严格导出”（AGENTS.md §三）。
- 数值断言必须附可复算脚本或明确标注来源。

---

## 10. 检查清单

```bash
python3 scripts/paper_inventory.py          # 更新 papers/PAPER_CATALOG.md 与 PAPER_INVENTORY.json
python3 scripts/paper_lint.py               # 生成 papers/PAPER_LINT_REPORT.md
python3 scripts/paper_lint.py --strict      # 有 ERROR 时退出码 1（CI 可用）
python3 scripts/repair_docx_zip.py --check  # 检查 Word 压缩包完整性
python3 scripts/normalize_frontmatter.py --check  # 检查 front-matter 字段是否规范
python3 scripts/fix_table_pipes.py --check       # 检查表格内未转义的 `|`
```

检查项：front-matter 必备字段、H1 标题、`$$` 平衡、禁用定界符、表格列数、图片存在性、图注格式、公式编号连续性、状态登记一致性。

检查范围说明：`paper_lint.py` 不检查 `sylva_papers/backup/`（冻结备份）、`academic/extracted/`（抽取中间产物）、`verify_scripts/` 与 `07-形式化代码/`（以 `.md` 存放的 Lean 源码），以及 `*_secNN.md`（长综述的章节片段，无独立标题）。这些文件仍保留在 `PAPER_INVENTORY.json` 中供检索。

---

*TOE-SYLVA 论文规范 v1.0 · 2026-12-25*
