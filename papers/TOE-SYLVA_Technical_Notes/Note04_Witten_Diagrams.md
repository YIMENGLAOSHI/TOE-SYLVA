---
title: "TOE-SYLVA 技术笔记 04：全息关联函数与 Witten 图"
short_title: "技术笔记 04：Witten 图"
author:
  - name: "TOE-SYLVA 合作组"
    affiliation: "Sylva 量子智能有限公司 / 中国北京"
    email: "toe-sylva@quantum.ai"
date: "2026-12-25"
version: "v1.0 — 初版"
status: DRAFT
keywords: ["AdS/CFT", "Witten 图", "边界关联函数", "Mellin 振幅", "大 N 展开"]
pacs: ["11.25.Tq", "11.25.Hf"]
msc: ["81T35", "83E30"]
language: "zh-CN"
license: "CC BY 4.0"
---

# TOE-SYLVA 技术笔记 04：全息关联函数与 Witten 图

> **摘要**　Witten 图是 AdS/CFT 中计算边界 CFT 关联函数的费曼图规则：每条线是体–边界或体–体传播子，每个顶点来自体的相互作用项，外腿连接到边界算符。本笔记从标量场在 AdS 中的传播子出发，整理 Witten 图的规则、大 $N$ 标度、Mellin 振幅表示，以及树级超引力近似的适用范围。我们强调 Witten 图是**大 $N$、强耦合、低能**极限下的微扰展开，不能无条件推广到有限 $N$ 或任意动量。
>
> **关键词**：AdS/CFT；Witten 图；边界关联函数；Mellin 振幅；大 N 展开

## 1. 引言

AdS/CFT 对偶的核心等式是配分函数等式 [1,2,3]：

$$
Z_{\mathrm{CFT}}[J] = Z_{\mathrm{AdS}}[\phi_0],
$$

其中 $J$ 是边界源，$\phi_0$ 是体标量场在边界上的渐近值。对 $J$ 取泛函导数，就得到边界算符的关联函数；在体侧，这些关联函数由 Witten 图计算 [3]。Witten 图因此成为连接“体引力微扰”与“边界量子场论”的桥梁。

本笔记的目标是整理标准规则，并指出常见误解：Witten 图不是 AdS/CFT 的“定义”，而是大 $N$ 强耦合极限下的半经典展开；树级图对应大 $N$ 的领先阶，圈图对应 $1/N$ 修正，高阶导数项对应弦论 $\alpha'$ 修正。

## 2. AdS 中的标量场

### 2.1 几何与运动方程

取 AdS$_{d+1}$ 的 Poincaré 坐标：

$$
ds^2 = \frac{\ell^2}{z^2}\left(dz^2 + dx_\mu dx^\mu\right), \quad \mu=0,\ldots,d-1,
$$

其中 $z>0$ 是径向坐标，边界在 $z=0$。标量场 $\phi$ 的质量 $m$ 满足

$$
(\Box - m^2)\phi = 0, \qquad m^2 \ell^2 = \Delta(\Delta - d),
$$

其中 $\Delta$ 是边界算符 $O$ 的共形维度。边界渐近行为为

$$
\phi(z,x) \sim z^{d-\Delta} \phi_0(x) + \cdots + z^{\Delta} \langle O(x)\rangle + \cdots.
$$

当 $\Delta > d/2$ 时，$z^{d-\Delta}$ 是源项，$z^\Delta$ 是响应项；当 $\Delta < d/2$ 时二者角色互换（需选择标准/替代量子化）。

### 2.2 体–边界传播子

欧几里得 AdS 中，连接边界点 $x'$ 与体点 $(z,x)$ 的体–边界传播子为

$$
K_\Delta(z,x;x') = C_\Delta \left(\frac{z}{z^2 + (x-x')^2}\right)^\Delta,
$$

其中

$$
C_\Delta = \frac{\Gamma(\Delta)}{\pi^{d/2}\Gamma(\Delta - d/2)}.
$$

在洛伦兹签名中，$x^2$ 替换为 $-(t-t')^2 + (\vec{x}-\vec{x}')^2$，并需指定 $i\epsilon$  prescription。传播子的形式由 AdS 等距群 $SO(d,1)$ 与边界共形群 $SO(d,1)$ 的表示论共同固定；这是 AdS/CFT 中“体等距 = 边界共形”的直接体现。

## 3. Witten 图规则

### 3.1 基本规则

对体作用量

$$
S = \int d^{d+1}X \sqrt{g}\left[\frac{1}{2}(\partial \phi)^2 + \frac{1}{2}m^2 \phi^2 + \frac{g}{3!}\phi^3 + \cdots\right],
$$

Witten 图的规则可概括为：

1. **外腿**：每个边界算符 $O_i(x_i)$ 对应一条从边界点 $x_i$ 连接到体顶点的体–边界传播子 $K_{\Delta_i}$。
2. **内线**：每个体–体传播子对应 $\langle \phi(X)\phi(Y)\rangle$。
3. **顶点**：每个相互作用项给出一个体顶点，乘以相应的耦合常数与对称因子。
4. **积分**：对每个体顶点坐标积分 $\int d^{d+1}X \sqrt{g}$。
5. **求和**：对所有满足外腿数的连通图求和；树级图没有圈，圈图给出 $1/N$ 修正。

例如，$\phi^3$ 接触图给出三点函数

$$
\langle O(x_1)O(x_2)O(x_3)\rangle_{\mathrm{tree}} = g \int d^{d+1}X \sqrt{g}\, K_{\Delta_1}(X;x_1) K_{\Delta_2}(X;x_2) K_{\Delta_3}(X;x_3).
$$

利用 AdS 积分公式，结果可写成边界共形不变的形式

$$
\langle O(x_1)O(x_2)O(x_3)\rangle = \frac{C_{123}}{|x_{12}|^{\Delta_1+\Delta_2-\Delta_3}|x_{23}|^{\Delta_2+\Delta_3-\Delta_1}|x_{31}|^{\Delta_3+\Delta_1-\Delta_2}},
$$

其中 $C_{123}$ 由 $g$ 与 $C_\Delta$ 决定。四点函数则包含接触图与交换图；交换图分解为不同体中间态的传播子。

![图 4 Witten 图：体顶点与边界算符](../figures/notes/note4_witten.png)

**图 4**　Witten 图示意：边界圆上的三个外腿算符通过体–边界传播子连接到一个体顶点。该图为树级接触图的几何示意，不表示具体数值。

### 3.2 大 $N$ 标度

在 AdS/CFT 中，Newton 常数与边界规范群秩 $N$ 的关系为 $G_N \sim \ell^{d-1}/N^2$，体作用量整体标度为 $O(N^2)$。若把单迹算符归一化为

$$
\langle O(x)O(0)\rangle \sim 1,
$$

则树级连通 $n$ 点函数标度为

$$
\langle O_1\cdots O_n\rangle_{\mathrm{conn, tree}} \sim N^{2-n}.
$$

例如，三点函数为 $O(1/N)$，四点函数为 $O(1/N^2)$。若改用 $\langle OO\rangle \sim N^2$ 的归一化，则整体再乘 $N^n$，树级 $n$ 点函数均为 $O(N^2)$。理解归一化约定是阅读 Witten 图文献时最容易出错的地方之一。

### 3.3 树级、圈级与弦修正

Witten 图的展开有三个层次：

- **树级超引力**：对应大 $N$ 领先阶，体侧只保留最低阶 Einstein–Hilbert 与标量动能项；这是最常见的形式。
- **圈图**：对应 $1/N$ 修正；圈图的计算需要体传播子与顶点，且可能涉及非平面图。
- **弦修正**：对应 $\alpha'$ 修正，即体作用量中的高阶导数项；在边界上表现为对大 $N$ 关联函数的高维算符贡献。

因此，Witten 图并不是“精确的 CFT 关联函数”，而是大 $N$、强耦合、低能展开的逐阶近似。有限 $N$ 或有限耦合时，需要弦论/量子引力的完整描述。

## 4. Mellin 振幅

### 4.1 定义

Mellin 振幅是把边界关联函数变换到 Mellin 动量空间的一种表示 [8,9]。对 $n$ 点函数，定义

$$
M(s_{ij}) = \int \prod_{i=1}^n d^d x_i \, \delta^d\left(\sum_i x_i\right) \prod_{i<j} |x_{ij}|^{-2a_{ij}} \langle O_1(x_1)\cdots O_n(x_n)\rangle,
$$

其中 $s_{ij}$ 与 $a_{ij}$ 由共形维度与 Mellin 变量确定，且满足 $\sum_j s_{ij} = \Delta_i$。Mellin 振幅的优点是：AdS 等距群在 Mellin 空间中表现为简单的约束，体交换图对应 Mellin 振幅的极点。

### 4.2 极点与体谱

在树级 Witten 图中，交换一个质量为 $m$、自旋为 $\ell$ 的体态会在 Mellin 振幅中产生极点：

$$
s_{ij} = \Delta_{\mathrm{intermediate}} + 2n, \quad n=0,1,2,\ldots
$$

极点的位置与留数编码了体谱与三点耦合。因此，Mellin 振幅可以被视为“边界 CFT 的散射振幅”：它把体时空的交换过程翻译成 Mellin 平面上的极点结构。

### 4.3 局限

Mellin 振幅并非唯一：接触项对应 Mellin 振幅中的多项式歧义，需要额外的物理条件（例如体局域性、Regge 极限）来固定。此外，Mellin 变换在收敛性上需要仔细处理，特别是当算符维度较大或存在接触项时。

## 5. 全息重构与体局域性

Witten 图给出了从体作用量到边界关联函数的“正向”映射；反过来，给定边界关联函数，能否重构体几何与体场？这是全息重构问题。已知：

- 在大 $N$、强耦合下，边界关联函数可以用树级 Witten 图很好地近似；
- 但边界数据并不唯一决定体几何：存在“全息等价”的体描述，需要额外假设（例如体局域性、因果性、量子纠错结构）来挑选；
- 边界关联函数在特定极限下可以探测体局域性，但“体局域性是否从 CFT 中涌现”仍是开放问题。

因此，Witten 图是理解全息对偶的有力工具，但不能被当作“体时空存在”的证明。

## 6. 与 TOE-SYLVA 的关系

TOE-SYLVA 主论文在“纠缠几何对偶”部分使用 AdS/CFT 作为主要范例 [10]。Witten 图提供了该范例中最具体的计算工具：它把“体几何”与“边界关联函数”之间的对应写成可计算的费曼规则。

本笔记的定位是**方法学补充**：主论文中的全息对偶陈述应明确其大 $N$、强耦合、低能极限；Witten 图的树级近似不应被表述为“精确对偶”。在 TOE-SYLVA 的“证明状态”治理中，涉及 Witten 图的结论应标注为“半经典/大 $N$ 近似”，而非“已证明的精确结果”。

## 7. 结论

Witten 图是 AdS/CFT 中计算边界关联函数的标准工具：体–边界传播子、体–体传播子、顶点积分与对称因子构成了完整的费曼规则。大 $N$ 标度、Mellin 振幅与体谱的极点结构揭示了全息对偶的丰富结构。但 Witten 图本质上是半经典展开，其适用范围限于大 $N$、强耦合、低能；有限 $N$ 与有限耦合的完整描述仍需弦论/量子引力。

## 致谢

感谢 TOE-SYLVA 合作组关于全息关联函数与 Mellin 振幅的讨论。

## 数据可用性声明

本笔记不包含新的数值数据。图 4 为示意图，由 `scripts/generate_note_figures.py` 生成。

## 利益冲突声明

作者声明无利益冲突。

## 版本历史

| 版本 | 日期 | 变更内容 |
|---|---|---|
| v1.0 | 2026-12-25 | 初版：综述 Witten 图规则、大 N 标度与 Mellin 振幅 |

## 参考文献

1. Maldacena J. M. The large $N$ limit of superconformal field theories and supergravity. Adv. Theor. Math. Phys. 2, 231–252 (1998). arXiv:hep-th/9711200.
2. Gubser S. S., Klebanov I. R., Polyakov A. M. Gauge theory correlators from noncritical string theory. Phys. Lett. B 428, 105–114 (1998). arXiv:hep-th/9802109.
3. Witten E. Anti-de Sitter space and holography. Adv. Theor. Math. Phys. 2, 253–291 (1998). arXiv:hep-th/9802150.
4. Aharony O., Gubser S. S., Maldacena J. M., Ooguri H., Oz Y. Large $N$ field theories, string theory and gravity. Phys. Rept. 323, 183–386 (2000). arXiv:hep-th/9905111.
5. Freedman D. Z., Mathur S. D., Matusis A., Rastelli L. Correlation functions in the CFT(d)/AdS(d+1) correspondence. Nucl. Phys. B 546, 96–118 (1999). arXiv:hep-th/9804058.
6. D'Hoker E., Freedman D. Z., Mathur S. D., Matusis A., Rastelli L. Graviton and gauge boson propagators in AdS(d+1). Nucl. Phys. B 562, 330–352 (1999). arXiv:hep-th/9902042.
7. Heemskerk I., Penedones J., Polchinski J., Sully J. Holography from conformal field theory. JHEP 0910, 079 (2009). arXiv:0907.0151.
8. Mack G. D-independent representation of Conformal Field Theories in D dimensions via transformation to auxiliary Dual Resonance Models. Scalar amplitudes. arXiv:0907.2407 (2009).
9. Penedones J. Writing CFT correlation functions as AdS scattering amplitudes. JHEP 1103, 025 (2011). arXiv:1011.1485.
10. TOE-SYLVA Collaboration. TOE-SYLVA: A Unified Framework for Entanglement-Geometry Duality, Counting Geometry, and Holographic Spacetime. v2.4 (2026). `papers/TOE-SYLVA_Master_Academic.md`.
