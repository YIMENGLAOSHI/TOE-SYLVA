# 空心定理存量降级方案（DRY-RUN 完成 · 待授权）

> **状态**：未执行。任何 `.lean` 存量未改动。
> **工具**：`scripts/hollow_demote.py`（默认 dry-run；写盘需 `--apply --confirm-token HOLLOW_DEMOTE_I_UNDERSTAND` 且 `backups/` 前置）
> **dry-run 报告**：`framework/hollow_demote_dryrun.json`

---

## 1. Dry-run 影响面（2026-12-23）

| 指标 | 数值 |
|---|---|
| 模式 | DRY_RUN（零写盘） |
| 受影响文件 | 21,954 |
| 待降级声明 | 544,131（hollow_guard 基线 544,130，差 +1 为边界形态） |
| 变换 | `theorem X : True := trivial` → `-- TODO(claim): X …` 行注释 |
| docstring | `/-- **Theorem**: … -/` → `-- TODO(doc): …` 行注释（避免悬空 docstring） |

变换样例（`sylva_formalization/Test.lean`）：

```lean
-- BEFORE
/-- All modules imported successfully -/
theorem all_modules_imported : True := trivial

-- AFTER
-- TODO(doc): All modules imported successfully
-- TODO(claim): all_modules_imported — was theorem all_modules_imported : True := trivial
```

**安全性设计**：
- 默认 dry-run；写盘必须双开关（`--apply` + 确认 token）；
- `backups/` 目录不存在则拒绝写盘；
- 只匹配 HOLLOW 形态（`: True := trivial`），**不触碰真证明、不触碰 `True ∧ True` 等其他形态**；
- 主张名与出处注释保留为 TODO 行，主张线索不丢。

## 2. 授权前必须确认的口径（三选一）

| 口径 | 动作 | 空心计数 | 主张线索 | 风险 |
|---|---|---|---|---|
| A. 降级为 TODO 注释 | hollow_demote（本工具） | → 0 | 保留（TODO 行） | 低；可逆性靠备份 |
| B. 直接删除声明块 | 另写删除器 | → 0 | 丢失（除非先出清单） | 中；需清单先行 |
| C. 不动存量，仅守门 | hollow_guard CI（已挂） | 544,130 冻结 | 保留 | 零；但债务显性存在 |

**推荐**：C 已生效（守门）；在 C 基础上按 **A** 分批降级（先 100 个文件试点 → 全量），B 不推荐。

## 3. 若授权 A 的执行序（预写，未执行）

```bash
# 0) 备份（必做）
robocopy sylva_formalization backups/sylva_formalization_2026xxxx /E /COPYALL
# 1) 试点 100 文件（改工具支持 --limit/--include-glob 后）
python scripts/hollow_demote.py --apply --confirm-token HOLLOW_DEMOTE_I_UNDERSTAND
# 2) 核对
python scripts/hollow_guard.py            # 应显示 now=0 (或大幅下降)
# 3) 更新基线（人工确认后）
python scripts/hollow_guard.py --update-baseline
# 4) 试编译抽样
lake build SYLVA_CHSHCore   # 冒烟
```

## 4. 未决

- **等待用户明确授权口径（A/B/C）与备份位置**。
- 在授权前，本工具只允许 dry-run；PR 合并后它随仓库分发，但 `--apply` 双开关防止误触。
