# 参照反例集（soundness evidence 用）

目的：给 `soundness_evidence` 一个可执行的证据来源，而不是"内核所以可信"。

## 用法

在本仓 socle 下注入下列已知错误，跑 `lake build`，统计检出数。

| # | 注入内容 | 期望结果 | 检出含义 |
|---|---|---|---|
| 1 | `theorem x : 1 = 2 := rfl` | build 失败 | 基本命题错误 |
| 2 | 删除 `import` 后使用依赖符号 | build 失败 | 依赖解析 |
| 3 | `sorry` 占据证明体 | build 报 warning（需配合 sorry 红线） | 未闭合目标 |
| 4 | 自造 `axiom` 顶替证明 | build 通过但 status_deriver 应标 tainted | 成色传染 |
| 5 | 类型签名与用法不匹配 | build 失败 | 类型检查 |
| 6 | universe 层级冲突 | build 失败 | 层级检查 |
| 7 | 递归定义未终止 | build 失败 | 终止性检查 |
| 8 | 实例冲突（两个 instance 同优先级） | build 失败或歧义 | 实例解析 |
| 9 | 隐式参数顺序错位 | build 失败 | 参数推断 |
| 10 | 命名空间遮蔽导致的定义替换 | build 通过，但语义已变 | 阴影声明（需人工比对） |
| 11 | 定义体细微改动但签名不变 | build 通过 | **语义漂移，内核不可检** |
| 12 | 前提被加强（结论未变、适用范围缩小） | build 通过 | **查错性质，内核不可检** |

## 关键结论

第 10–12 项是 `lake build` **结构上无法检出**的类别，必须靠人工 fidelity 复核与 statement_hash 比对。

因此 `soundness_evidence.detected` 只允许声明类型/闭合类检出率；任何声称检出 10–12 项的记录应被判为不可信。
