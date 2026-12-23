# 空心定理治理提案（Hollow Theorem Governance）— 2026-12-23

> 提案方：axiom-debt-dashboard / claim-proof-graph 全量审计（外部复算）；
> 本仓数据独立复算：`scripts/hollow_guard.py`（零依赖，同口径可复现）。

## 1. 问题定量（本仓自算，2026-12-23）

| 口径 | 数值 |
|---|---:|
| 空心定理（`X : True := trivial` 形态，活跃树） | **544,130** |
| 含空心定理的 .lean 文件 | 21,953 |
| 真实证明率（scripts/proof_rate.py 自报） | 0.4665%（trivial/rfl 99.52%） |

与外部审计（axiom-debt-dashboard `full_audit.py`）的 544,173 计数差 43 条（0.008%），
归因于正则对 `def`/`abbrev` 形态的边界处理差异；两套工具互相印证同一数量级。

**关键事实**：空心定理层（54 万）远大于 axiom 层（349 条声明 / README 口径 478）。
「证明深度空心化」（DEVELOPMENT_DIRECTIONS §1）的主体不在公理债务，**在空心定理**。

## 2. 治理原则（生成器侧单点，反对逐条改写）

1. **棘轮只降不升**：`scripts/hollow_guard.py` 以基线模式跑 CI——存量 544,130 只许下降，
   新增即 FAIL。任何新代码不得引入新的 `X : True := trivial`。
2. **生成器单点修复**：空心定理是批量模板生成器产物（v9.5 Comprehensive Advancement 族，
   docstring 写「Theorem 1.x」而证明体是 trivial）。修复点在生成器模板：
   - 有真实证明的 → 生成真实证明体；
   - 无法证明的 → **不要伪装成 theorem**，改为 `abbrev`/`def` 文档占位或移到
     `docs/` 说明，或用 `opaque`/注释块明确标注「未证主张」；
   - 结论为 `True` 的空公理声明（另有 3 条 axiom 形态）→ 实义化或注销
     （DEVELOPMENT_DIRECTIONS 里程碑 5 已有此要求）。
3. **登记先行**：`framework/axiom_registry_mvp.csv`（349 条声明四分类：
   CLEARABLE 111 / SCHEMA 37 / PLACEHOLDER 3 / PRIMITIVE 198）随本 PR 入仓，
   可直接作为《公理登记表》（里程碑 1）的 MVP 底稿。

## 3. 本 PR 内容

| 文件 | 内容 |
|---|---|
| `scripts/hollow_guard.py` | 空心定理守门器（棘轮基线 + 库存输出） |
| `framework/hollow_theorem_baseline.json` | 棘轮基线：544,130（2026-12-23） |
| `framework/hollow_theorem_inventory.json` | 库存清单（Top 500 文件 + 总量） |
| `framework/axiom_registry_mvp.csv` | 349 条 axiom/postulate/constant 四分类台账 |
| `framework/hollow_governance_proposal.md` | 本文件 |

## 4. 建议接入点

- CI：`python3 scripts/hollow_guard.py` 挂入现有流水线（与 `verify_honest_repo.py`
  同级）；存量清偿后由维护者跑 `--update-baseline` 下调基线。
- 生成器（v10 模板）：把「禁止输出 `: True := trivial`」写进模板 lint。
- 外部对应工具（互为独立实现、可交叉复核）：
  `YIMENGLAOSHI/axiom-debt-dashboard` 的 `tools/full_audit.py` 与
  `YIMENGLAOSHI/claim-proof-graph` 的 `tools/extract_toe_claims.py`。

## 5. 口径边界

- 空心定理按形态（`: True := trivial|by trivial`）计数，不含 `sorry`（98 条另有统计）；
- 棘轮守门不判断单条定理真假，只防增长——清偿 PR 需要 Lean 内核逐条验证，
  不在守门器职责内；
- 清单 Top 500 已覆盖绝大多数存量（401 条/文件为单文件峰值）。
