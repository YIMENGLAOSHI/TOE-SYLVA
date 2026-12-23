# v9.5 批量族生成器考古报告（S10 观察项）

> **日期**: 2026-12-23
> **性质**: 考古/观察（不是新判定；不改存量）
> **方法**: 本地静态分析，零依赖，可复跑
> **关联**: `framework/hollow_governance_proposal.md`、`scripts/hollow_guard.py`、外部审计 axiom-debt-dashboard `docs/RESULTS_full.md`

---

## 1. 结论摘要

1. **命名批量族 `SYLVA_Proven*R*M*` 已不在 git 索引与工作树**（`git ls-files` 命中 0；manifest 记录 119,831 文件 / 2.12 GB / 6,521 万行）。其处置路径是 `framework/ci_slimming_phase1_report.md` 的 Phase 2 `git rm --cached`（设计为「移出索引、保留工作树」，当前检出工作树亦无残留）。
2. **空心定理债务 544,130 条仍全部在活跃树**，分布在 21,950 个 `.lean` 文件中（占 SylvaFormalization 下 22,327 个 `.lean` 的 98.3%）。这不是「少数批量文件」的债务，而是**全库模板化生成的普遍指纹**。
3. 生成器脚本本体**未入库**（与 §2.3「批量生成器处置：停产」一致；仓库内只有清单/统计侧脚本 `generate_batch_manifest.py` / `proof_rate.py`，它们只度量、不生成）。
4. 模板指纹可逆向：固定槽位词表 + `theorem {name} : True := trivial` + docstring `/** **Theorem**: {name} in {Topic}. */`。**单点修复入口在「模板/生成器」层，不在逐条改写层**——与治理提案一致，并由本次考古加固。

## 2. 空心密度分布（生成器指纹）

每文件空心条数的聚类（top）：

| 空心条数/文件 | 文件数 | 解读 |
|---|---:|---|
| 401 | 1 | `SYLVA_ConnectionLaws_Extended.lean`（手写扩展清单的极端离群） |
| 35 | 11 | `SYLVA_CertifiedAlgorithms` 等单文件 35 槽位族 |
| 30 | 4,820 | 带序号后缀槽位（`fundamental_theorem_2_0` 型），Section 2+ 展开 |
| 26 | 7,845 | 标准 Section 模板（26 槽位） |
| 22 | 2,457 | 紧凑 Section 模板 |
| 20 / 19 / 23 … | 其余 | 同族变体 |

**同质性极高**：85% 以上的空心定理落在 30/26/22/20 这四档密度里，说明产出端只有少数几个模板分支（与「每版新增 40 个模板模块 × 14–19 条定理」的 v10 前纯量扩张路线同源；本库 v9.x 槽位数更高一档）。

## 3. 模板逆向（抽样可复现）

典型体例（`SYLVA_AbelianVarieties21.lean`、`SYLVA_AIAlignment1.lean`、`SYLVA_AITopic101.lean`）：

```lean
theorem fundamental_theorem : True := trivial

/-- **Theorem**: existence_result in AbelianVarieties2. -/
theorem existence_result : True := trivial

/-- **Theorem**: uniqueness_theorem in AbelianVarieties2. -/
theorem uniqueness_theorem : True := trivial
```

槽位词表（全库名称前缀计数，top）：

| 前缀 | 出现次数 |
|---|---:|
| `existence*` | 25,528 |
| `fundamental*` | 25,480 |
| `symmetry*` | 21,706 |
| `hierarchical*` | 21,630 |
| `convergence*` / `stability*` | 各 19,948 |
| `duality*` / `uniqueness*` / `topological*` / `geometric*` | 各 ≈19,800 |

主题名插值（`AbelianVarieties2`、`AIAlignment`、`AITopic10`…）+ 可选序号后缀（`_2_0`）构成模块名扩张——这就是「40 个模板模块/版」的展开机制。

## 4. 与外部审计的交叉验证

| 口径 | 数值 | 来源 |
|---|---|---|
| 空心定理（`X : True := trivial`） | 544,130 | 本仓 `hollow_guard.py`（基线） |
| 同上（独立复算） | 544,173 | axiom-debt-dashboard `full_audit.py`（差 0.008%，正则细节差） |
| TOE 自报 trivial 率 | 99.52% | `scripts/proof_rate.py` |
| 命名批量族（manifest 期） | 119,831 文件 | `framework/batch_module_manifest.json` |

四方互证：问题定位在**模板生成层**，且对方自报口径（trivial 99.52%）早已暴露同源事实。

## 5. 生成器侧单点修复入口（按可行性排序）

1. **守门（已挂 CI，本 PR）**：`hollow-ratchet` job 跑 `scripts/hollow_guard.py`，存量只降不升。任何 PR 新增 `: True := trivial` 直接 FAIL。**这是当前唯一需要立刻执行的动作。**
2. **模板改写（若生成器复产）**：模板槽位降级为文档占位（`--/ TODO(claim): …`）或省略；能证的出真证明，不能证的不产出定理。生成器已停产，此项属「复产门禁」。
3. **存量批量转换（可选，量力）**：模板同质性极高 → 可用一次正则变换把 `theorem X : True := trivial` 批量降级为 `/-- TODO(claim): X --/` 声明或直接删除。**注意**：544k 条删除是破坏性动作，须先备份 + 明确口径（删定理 or 降文档），未获授权前不做。
4. **反向蒸馏（TOE 既定方向一）**：把模板语料当「平凡定理生成器基准」（miniF2F 反面教材）做元研究产出——负资产转可引用研究品，本报告即该方向的第一份考古输入。

## 6. S10 观察项登记

| 字段 | 内容 |
|---|---|
| id | S10-OBS-01 |
| 标题 | 空心定理债务的真实主体是全库模板指纹，不是孤立批量文件 |
| 触发 | S9-19 全量化审计 + 本考古 |
| 关键事实 | 544,130 空心定理 / 21,950 文件 / 密度聚类 30-26-22-20 / 词表前缀 10 个占 80% |
| 去向 | ① CI 棘轮（已挂）；② 复产门禁模板条款；③ 反向蒸馏语料标注规范 |
| 证伪线 | 若后续发现空心定理主要由非模板路径（逐条手写）产生，则本观察的「生成器侧单点修复」前提失效 |

## 7. 复跑

```bash
python3 scripts/hollow_guard.py            # 存量核对（CI 同款）
python3 scripts/generate_batch_manifest.py # 批量族清单（当前应报 0 命中）
python3 scripts/proof_rate.py              # TOE 自报证明率
```

---

*本报告只观察与登记，不修改任何 `.lean` 存量。任何批量转换需另行授权与备份。*
