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
