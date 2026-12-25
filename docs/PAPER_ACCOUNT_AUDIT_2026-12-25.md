# YIMENGLAOSHI 全账号论文文件规范化审计（2026-12-25）

> 范围：GitHub 账号 `YIMENGLAOSHI` 下全部 **135** 个仓库（121 个活跃 + 14 个归档）。
> 规范：TOE-SYLVA `docs/PAPER_STANDARDS.md` v1.0；工具：`scripts/account_paper_govern.py`。
>
> 只做格式与元数据层面的规范化（front-matter、H1、表格管道符、Word/PDF 元数据），不改写科学结论。每个发生改动的仓库根目录生成 `PAPER_AUDIT.md`。

## 一、总览

- 发生改动并推送的仓库：**40** 个（含 TOE-SYLVA 主论文配图版与 39 个仓库的论文治理）
- 无需改动（已符合或无论文类文件）：**95** 个
- 归档仓库：14 个；其中 3 个有改动（`PFE`、`frontier-breakthrough`、`observer-method-gardener`），按「临时解除归档 → 推送 → 恢复归档」处理，最终归档状态已恢复
- 活跃仓库改动汇总（不含 TOE-SYLVA 主论文专项）：

  - 论文类 Markdown：**446** 篇获得或规范化 front-matter（新增 429 篇、规范化 17 篇）
  - 表格管道符修复：**565** 处
  - Word 元数据补全：**206** 个；PDF 元数据补全：**80** 个

> 说明：`other-med-literature`、`njmu-literature` 为文献评论库，已排除 `critiques/`、`exports/` 下的评论文件；仅保留其自有论文/文档的规范化。`score-universal-ir` 等仓库只补 PDF 元数据。

## 二、改动仓库明细

| 仓库 | 提交 | md 总数 | 论文类 | front-matter 新增 | 规范化 | 表格修复 | docx 元数据 | pdf 元数据 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| `CDSI` | `ed7c06912` | 59 | 26 | 26 | 0 | 20 | 13 | 0 |
| `PFE` | `049e87776` | 2156 | 311 | 307 | 4 | 376 | 1 | 0 |
| `ai-lean-math` | `164972a80` | 5 | 0 | 0 | 0 | 1 | 0 | 0 |
| `ai-revit-refactored` | `9b919a8a3` | 17 | 0 | 0 | 0 | 1 | 0 | 0 |
| `atg-interface-deconstruction` | `90e4899f9` | 55 | 1 | 1 | 0 | 13 | 0 | 0 |
| `bioir-spec` | `bbeda5877` | 10 | 2 | 2 | 0 | 0 | 2 | 0 |
| `bloombloomgarden` | `7bb9a35ac` | 126 | 41 | 33 | 8 | 20 | 3 | 0 |
| `ctdna-internal-archive` | `8139f784b` | 20 | 4 | 4 | 0 | 0 | 0 | 0 |
| `ctdna-modeling` | `c167445a6` | 19 | 5 | 5 | 0 | 98 | 1 | 6 |
| `degeneracy-phase-study` | `1fd962192` | 5 | 0 | 0 | 0 | 1 | 0 | 0 |
| `evidence-schema` | `8b30943bb` | 65 | 14 | 14 | 0 | 2 | 1 | 1 |
| `flora-vcell-audit` | `11b815abd` | 15 | 4 | 4 | 0 | 0 | 0 | 1 |
| `frontier-breakthrough` | `9f8a88ac4` | 86 | 5 | 5 | 0 | 14 | 61 | 0 |
| `garden-cases` | `e3eafef43` | 9 | 1 | 1 | 0 | 0 | 0 | 0 |
| `garden-cea` | `e10a409a5` | 14 | 0 | 0 | 0 | 0 | 7 | 0 |
| `garden-device-briefs` | `a3fa822c8` | 15 | 0 | 0 | 0 | 0 | 6 | 0 |
| `garden-enclosure` | `626a5948e` | 13 | 1 | 1 | 0 | 0 | 0 | 0 |
| `garden-memristor` | `1e4109757` | 12 | 1 | 1 | 0 | 0 | 0 | 0 |
| `garden-nv-char` | `53a373301` | 12 | 1 | 1 | 0 | 0 | 0 | 0 |
| `garden-openbim-adapter` | `2eef0fc1d` | 12 | 0 | 0 | 0 | 0 | 75 | 0 |
| `garden-registry` | `8e25f2eb3` | 8 | 2 | 2 | 0 | 0 | 0 | 0 |
| `garden-stage-gate` | `d96e1c4b3` | 13 | 1 | 1 | 0 | 0 | 0 | 0 |
| `garden-survey` | `a12a03e83` | 11 | 1 | 1 | 0 | 0 | 0 | 0 |
| `garden-vo2` | `a7cda2ccc` | 12 | 1 | 1 | 0 | 0 | 0 | 0 |
| `genome-evolution-platform` | `fb9269140` | 63 | 12 | 7 | 5 | 2 | 4 | 0 |
| `hoptether` | `e030bce60` | 6 | 0 | 0 | 0 | 1 | 0 | 0 |
| `humanoid-joint-bench` | `f2086e35f` | 6 | 0 | 0 | 0 | 1 | 0 | 0 |
| `observer-method-gardener` | `af7e0bdc7` | 86 | 0 | 0 | 0 | 8 | 0 | 0 |
| `other-med-literature` | `c98b5e93a` | 2765 | 0 | 0 | 0 | 1 | 1 | 0 |
| `proof-kernel-m0` | `d44e1b469` | 10 | 0 | 0 | 0 | 2 | 0 | 0 |
| `score-universal-ir` | `3bb2a9ee7` | 47 | 0 | 0 | 0 | 0 | 0 | 70 |
| `seam-audit` | `d8f6e7c6f` | 14 | 0 | 0 | 0 | 1 | 0 | 0 |
| `sylva-compile-baseline` | `4a173fe6a` | 12 | 0 | 0 | 0 | 1 | 0 | 0 |
| `sylva-ctia` | `b8ce5c102` | 9 | 3 | 3 | 0 | 0 | 0 | 0 |
| `sylva-sfra` | `1fa049b76` | 27 | 1 | 1 | 0 | 0 | 3 | 1 |
| `sylva-vea` | `4be530bf3` | 5 | 2 | 2 | 0 | 0 | 0 | 0 |
| `urban-rural-cluster-sim` | `a70ce8600` | 23 | 5 | 5 | 0 | 0 | 27 | 1 |
| `vehicle-universal-ir` | `78a362bcd` | 3 | 0 | 0 | 0 | 1 | 0 | 0 |
| `yimeng2026` | `da52b282f` | 5 | 1 | 1 | 0 | 1 | 1 | 0 |

## 三、TOE-SYLVA 主论文专项（同轮）

- 提交 `c3dca12eb` 与后续 v2.2 更新：主论文中/英文 v2.4，新增 12 个主题 × 2 语言共 24 张 220 dpi 插图（含 8 张三维图：层级堆叠、Flamm 抛物面虫洞、Berry 曲率、体素 Young 图、三维环面谱曲线、AdS$_3$/CFT$_2$ 纠缠楔、全息张量网络、SYZ 纤维化、复本虫洞等）；新增附录 C「几何与全息三维图解」、附录 D 复现指南、12 幅图目录、8 个编号表格与表格目录、BibTeX 引用条目、PACS/MSC 分类号、封面与目录、图注、版本历史与数据可用性；重建 docx/pdf（A4）。
- 新增 `docs/PAPER_STANDARDS.md`、`papers/PAPER_CATALOG.md`、`papers/PAPER_LINT_REPORT.md`、`scripts/paper_lint.py` 等规范资产。

## 四、未改动仓库

其余 95 个仓库经检查无需改动：论文类 Markdown 已具备规范 front-matter，或仓库仅含 README/指南/代码/数据文件（不属论文类）。

*ClawsGO Science Agent · 2026-12-25*
