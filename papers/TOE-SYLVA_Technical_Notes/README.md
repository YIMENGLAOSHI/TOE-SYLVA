# TOE-SYLVA 技术笔记系列（Technical Notes）

> **状态**：DRAFT（综述性技术笔记，非正式定理声明）
> **版本**：v1.0（2026-12-25）
> **许可**：CC BY 4.0
> **配图脚本**：`scripts/generate_note_figures.py`

---

## 系列说明

本系列是 TOE-SYLVA 主论文（`papers/TOE-SYLVA_Master_Academic.md` / `_CN.md`）的**综述性技术笔记**，目的是把主论文涉及的全息对偶、黑洞信息、拓扑序与低维引力等主题，整理成可独立阅读的短篇导览。

与主论文和专题论文的区别：

- **不提出新的定理、公理或数值结论**；
- 以标准文献为主线，明确区分“已建立结果”“猜想/有效描述”“仅具启发性的类比”；
- 每篇附一张示意图（由 `scripts/generate_note_figures.py` 生成），图注明确标注“示意”；
- 状态统一为 `DRAFT`，措辞按 `docs/PAPER_STANDARDS.md` 的 DRAFT 级别处理。

## 文件清单

| 编号 | 文件 | 主题 | 配图 |
|---|---|---|---|
| 01 | [`Note01_Holographic_Complexity.md`](Note01_Holographic_Complexity.md) | 全息复杂度：CV、CA 与张量网络 | `figures/notes/note1_complexity.png` |
| 02 | [`Note02_Firewalls_EREPR.md`](Note02_Firewalls_EREPR.md) | 火墙、互补性与 ER=EPR | `figures/notes/note2_amps.png` |
| 03 | [`Note03_BlackHole_Microstates.md`](Note03_BlackHole_Microstates.md) | 黑洞微观态计数：D-膜、毛球与微观态几何 | `figures/notes/note3_fuzzball.png` |
| 04 | [`Note04_Witten_Diagrams.md`](Note04_Witten_Diagrams.md) | 全息关联函数与 Witten 图 | `figures/notes/note4_witten.png` |
| 05 | [`Note05_Topological_Entanglement.md`](Note05_Topological_Entanglement.md) | 拓扑纠缠熵与任意子模型 | `figures/notes/note5_anyon.png` |
| 06 | [`Note06_AdS2_Schwarzian.md`](Note06_AdS2_Schwarzian.md) | AdS₂/CFT₁ 与 Schwarzian 作用量 | `figures/notes/note6_schwarzian.png` |

## 与主论文的对应关系

| 技术笔记 | 主论文相关章节/主题 |
|---|---|
| 01 全息复杂度 | 纠缠几何对偶、全息时空（扩展方向） |
| 02 火墙与 ER=EPR | 黑洞信息、复本虫洞与 Page 曲线 |
| 03 黑洞微观态 | 计数几何、BPS 态与黑洞熵 |
| 04 Witten 图 | AdS/CFT 关联函数与体–边界对应 |
| 05 拓扑纠缠熵 | 拓扑序、任意子与量子信息 |
| 06 AdS₂/CFT₁ | SYK、JT 引力与低维全息 |

## 复现

```bash
python3 scripts/generate_note_figures.py
python3 scripts/paper_lint.py
python3 scripts/paper_inventory.py
```

## 引用

如引用本系列，请同时引用主论文与对应原始文献：

> TOE-SYLVA Collaboration. *TOE-SYLVA Technical Notes*, v1.0 (2026). `papers/TOE-SYLVA_Technical_Notes/`.

---

*本系列为综述性技术笔记；所有物理结论的最终判断请以原始期刊/预印本论文为准。*
