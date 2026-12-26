# 接受门（FA-001 实现）

本目录是 FA-001 的落地实现：schema + 单条校验器 + 仓库级门禁 + 信任锚登记。

## 与证明成色的关系

证明成色由 `toe-verification` 仓的 `scripts/status_deriver/derive.py` 产出 `status.json`（declarations / axiom_raw / sorry_code / 传染 / 健康度六类）。该仓已归档（只读），代码仍可直接调用。

本目录负责**接受成色**：证明干净之后，这个命题能不能被引用。两者正交，不重复实现。

## 为什么不能只靠 status.json

`status.json` 回答"有没有 sorry / axiom、是否被传染"，回答不了：

1. 形式化的命题是不是**真正要证的那个**（查错性质：加了限制前提，定理弱一圈，内核全通过）
2. 生成者与检查器是否**共享同一份写错的规范**（共享盲区）
3. 信任链在哪里终止（审计无限递归）
4. 结论失效后**谁来撤、撤到哪**（接受后失效）

## 三证

- **健全性**：验证器能查出这类错误，需要参照反例集检出率，不接受"它是内核"。
- **独立性**：与生成者不共享盲区。换模型 / 换提示 / 多轮自我批评**不构成**独立性证据。
- **目标保真**：人工签署的规范复核，`fidelity.statement_matches_intent` 必须显式取值。

## 文件

| 文件 | 作用 |
|---|---|
| `acceptance.schema.json` | 机器校验 schema |
| `validate_acceptance.py` | 单条记录校验，输出四态与阻断原因 |
| `gate.py` | 合并 `status.json` 与全部记录，输出仓库级门禁结论 |
| `trust_anchors.json` | 信任链终止点登记，每条须有公开可读引用 |
| `examples/` | 完整填写示例 + 参照反例集 |

## 合并规则

```
if proof_status_ref.tainted:              -> unaccepted
elif health_class != clean:               -> 上限 provisional
elif 缺 trust_anchor / fidelity.reviewer   -> unaccepted
elif risk=high 且缺 independent_checker    -> unaccepted
elif statement_matches_intent != yes:     -> provisional
else:                                     -> accepted
```

`gate.py` 直接读 `status.json` 的 `health_class`，不自行重算 sorry / axiom。

## 用法

```bash
python framework/acceptance/validate_acceptance.py framework/acceptance/examples/EXAMPLE.acceptance.json

python framework/acceptance/gate.py \
  --status framework/proof_status_derived/status.json \
  --records framework/acceptance/examples \
  --anchors framework/acceptance/trust_anchors.json
```

退出码：0 全 accepted；1 存在 provisional；2 存在 unaccepted / revoked。

## 一条纪律

本目录是唯一有权把 `status` 从 `provisional` 升到 `accepted` 的地方。其他仓只能引用，不能自行升级。

## v2 新增：四条可检查的接受条件（2026-12-26）

来源是一次真实的社区事故：某联合声明宣布"comparator 与官方内核均通过"，但未公布具体工具版本与详细输出日志；
同时捆绑的两个旧版检查器因不支持证明中的某种类型而返回退出码 2，页面注明**这不意味着证明被拒绝**。
两个失败模式都可写成检查。

| 检查 | 规则 | 判级 |
|---|---|---|
| 版本必须精确 | `checker.version` 含 `4.x` / `latest` / `TBD` 等通配写法 | unaccepted |
| 退出码必须解释 | `checker.exit_codes` 缺失，或非零码无 `meaning` | unaccepted |
| 覆盖必须有边界 | `coverage.scope` 或 `coverage.out_of_scope` 为空 | unaccepted |
| 字节一致须有证据 | `build.claimed_bit_identical=true` 但 hash 不足两个或不相等 | unaccepted |

### 为什么是这四条

- **版本**：`4.x` 在一年后无法重跑。可复核的前提是工具链字符串具体到能装回去。
- **退出码**：非零只代表检查器**无法判定**，不代表证伪；把两者混同会同时冤枉真证明、放过假证明。要求写 `meaning`，等于强制区分"不支持"与"不成立"。
- **覆盖**：`proved` 没有边界就是过度宣称。`out_of_scope` 是让人明确说出"哪些没证"。
- **字节一致**：自举构建可以声称逐字节相同，但声称必须给两个 hash，否则只是修辞。

### 实测

| 样例 | 结果 |
|---|---|
| 更新后的示例（精确版本、三条退出码含义、覆盖边界、未声称字节一致） | `provisional`（statement weaker than intent，符合原设计） |
| 反面样例（`4.x` + 退出码 2 无解释 + 缺 out_of_scope + 假字节一致） | `unaccepted`，四条 blocker 全部命中 |

### 向后不兼容

`coverage` 现为必填。旧记录不补这一项会直接判 `unaccepted`——这是有意为之：
本次变更本身就是在纠正"已证明但没人说清证明范围"的状态，对旧记录放宽等于保留那个状态。

## v2 附带：两个校验器的规则统一

改造前 `validate_acceptance.py` 与 `gate.py` 各持一套判断逻辑，v2 的四条新检查只进了前者。
分叉的结果很明确：**弱的那一个会成为绕过路径**——用 `gate.py` 就绕过了覆盖边界与版本精确性。

现在 `gate.py` 直接 `from validate_acceptance import check`，判决只有一个来源；
`gate.py` 只保留它独有的能力：`trust_anchor.id` 与 `trust_anchors.json` 注册表交叉校验，以及合并 `status.json` 的证明颜色。

实测两个工具的判决完全一致：

| 输入 | `validate_acceptance.py` | `gate.py` |
|---|---|---|
| 更新后示例 | `provisional` exit 1，0 blocker | `provisional` exit 1，0 blocker |
| 反面样例 | `unaccepted` exit 2，4 blocker | `unaccepted` exit 2，4 blocker |
