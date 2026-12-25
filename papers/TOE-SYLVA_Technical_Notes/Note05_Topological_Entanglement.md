---
title: "TOE-SYLVA 技术笔记 05：拓扑纠缠熵与任意子模型"
short_title: "技术笔记 05：拓扑纠缠熵与任意子"
author:
  - name: "TOE-SYLVA 合作组"
    affiliation: "Sylva 量子智能有限公司 / 中国北京"
    email: "toe-sylva@quantum.ai"
date: "2026-12-25"
version: "v1.0 — 初版"
status: DRAFT
keywords: ["拓扑序", "拓扑纠缠熵", "任意子", "模张量范畴", "拓扑量子计算"]
pacs: ["03.67.Lx", "03.65.Vf"]
msc: ["81P45", "18M20"]
language: "zh-CN"
license: "CC BY 4.0"
---

# TOE-SYLVA 技术笔记 05：拓扑纠缠熵与任意子模型

> **摘要**　拓扑纠缠熵是拓扑序的全局标志：对有能隙的二维拓扑有序态，纠缠熵除面积律项外还含一个普适常数 $-\gamma$，其中 $\gamma=\log\mathcal{D}$，$\mathcal{D}$ 是任意子模型的总量子维度。本笔记综述拓扑纠缠熵的定义、Kitaev–Preskill/Levin–Wen 提取方法、任意子融合与编织、模张量范畴（MTC）的形式结构，以及其在拓扑量子计算中的角色。我们强调 $\gamma$ 是“拓扑序”的不变量，而不是对全息纠缠熵的替代；二者描述的是不同物理。
>
> **关键词**：拓扑序；拓扑纠缠熵；任意子；模张量范畴；拓扑量子计算

## 1. 引言

Landau–Ginzburg 范式用局域序参量分类对称破缺相；但分数量子霍尔态、量子自旋液体等物相没有局域序参量，却具有长程纠缠与分数化激发。这类物相被称为**拓扑序** [1]。拓扑序的几个特征包括：

- 基态在环面上的简并度依赖拓扑；
- 激发是任意子（anyon），具有分数统计；
- 边缘态由拓扑场论描述；
- 没有局域序参量，不能由 Landau 理论刻画。

Kitaev 与 Preskill [2] 以及 Levin 与 Wen [3] 指出，拓扑序可以在基态纠缠熵中留下一个普适常数：拓扑纠缠熵。它把“长程纠缠”从抽象概念变成可计算的拓扑不变量。

## 2. 拓扑纠缠熵

### 2.1 面积律与拓扑修正

对于有能隙的二维局域哈密顿量，基态子区域 $A$ 的纠缠熵满足面积律：

$$
S_A = \alpha |\partial A| - \gamma + o(1),
$$

其中 $|\partial A|$ 是边界长度，$\alpha$ 是非普适的面积系数，$\gamma$ 是普适的拓扑修正。对拓扑有序态，

$$
\gamma = \log \mathcal{D},
$$

$\mathcal{D}$ 是任意子模型的总量子维度（见 §3）。对无拓扑序的平庸有能隙态，$\gamma=0$。

这个公式的物理意义是：面积律来自边界附近的局域纠缠；而 $-\gamma$ 来自拓扑序的长程纠缠结构，是全局的、对局域形变不敏感的。因此 $\gamma$ 可以作为拓扑序的“序参量”。

### 2.2 提取方法

直接拟合 $S_A = \alpha |\partial A| - \gamma$ 需要知道 $\alpha$，而 $\alpha$ 依赖具体模型与截断。为了消去面积律项，Kitaev–Preskill [2] 与 Levin–Wen [3] 分别提出了区域组合方法：

- **Kitaev–Preskill 组合**：取三个相邻区域 $A,B,C$，计算 $S_A,S_B,S_C,S_{AB},S_{BC},S_{AC},S_{ABC}$ 的线性组合，使边界长度项相消，留下与 $\gamma$ 成正比的常数。
- **Levin–Wen 组合**：取四个区域（或一个环状分区），通过类似的线性组合消去面积律，提取 $\gamma$。

具体组合的符号与系数依赖分区约定；在理想的无能隙边缘、无角点修正的极限下，组合给出 $-\gamma$ 或与之成正比的量。实际计算中需要注意：

- **角点修正**：分区边界的角点会产生额外常数项，需通过几何设计或外推消除；
- **有限尺寸修正**：$o(1)$ 项在有限系统中不可忽略，需做尺寸外推；
- **边缘态**：有能隙边缘时，边缘模可能贡献额外纠缠；有手征边缘时需小心；
- **基态简并**：在拓扑简并子空间中，不同基态的纠缠熵可能不同；需指定态或取混合。

### 2.3 例子：环面码

环面码（toric code）是最简单的 $\mathbb{Z}_2$ 拓扑序模型 [4]。它有四种任意子：真空 $1$、电荷 $e$、磁通 $m$、费米型复合 $\varepsilon=e\times m$。总量子维度为 $\mathcal{D}=2$，因此

$$
\gamma = \log 2.
$$

环面码的基态在环面上有 4 重简并；其拓扑纠缠熵可以通过 Kitaev–Preskill 组合数值提取。环面码也是量子纠错码的原型：拓扑简并子空间编码逻辑量子比特，局域错误不能改变拓扑荷。

## 3. 任意子与融合规则

### 3.1 融合代数

二维拓扑序中的激发按任意子类型 $a,b,c,\ldots$ 分类。两个任意子 $a,b$ 融合时可以产生多种结果：

$$
a \times b = \sum_c N_{ab}^c \, c,
$$

其中 $N_{ab}^c$ 是非负整数，称为融合系数。若对任意 $a,b$ 只有一个 $c$ 且 $N_{ab}^c=1$，则称任意子为阿贝尔的；若存在多个融合通道或 $N_{ab}^c>1$，则称为非阿贝尔的。

每个任意子 $a$ 有量子维度 $d_a$，满足

$$
d_a d_b = \sum_c N_{ab}^c d_c, \qquad \mathcal{D} = \sqrt{\sum_a d_a^2}.
$$

阿贝尔任意子的 $d_a=1$；非阿贝尔任意子的 $d_a>1$。总量子维度 $\mathcal{D}$ 出现在拓扑纠缠熵 $\gamma=\log\mathcal{D}$ 中，因此 $\gamma$ 编码了任意子模型的全局信息。

### 3.2 编织与拓扑自旋

任意子在二维空间中交换时，波函数获得拓扑相位，由 $R$ 矩阵描述：

$$
R_{ab}^c: \quad \text{交换 } a,b \text{ 产生相位}.
$$

任意子还可以有拓扑自旋 $\theta_a$（绕自身旋转 $2\pi$ 的相位）。编织与融合不是独立的：它们满足五边形（F 矩阵）与六边形（R 矩阵）相容性条件，构成模张量范畴（modular tensor category, MTC）的公理体系 [5,6]。

### 3.3 例子：Fibonacci 任意子

Fibonacci 任意子模型只有两种粒子：真空 $1$ 与非阿贝尔任意子 $\tau$。融合规则为

$$
\tau \times \tau = 1 + \tau.
$$

量子维度满足 $d_\tau^2 = 1 + d_\tau$，因此 $d_\tau = \phi = (1+\sqrt{5})/2$（黄金比例），总量子维度为

$$
\mathcal{D} = \sqrt{1+\phi^2}.
$$

Fibonacci 任意子的编织可以近似实现通用量子门，是拓扑量子计算的重要候选 [7]。

![图 5 任意子融合树与编织示意](../figures/notes/note5_anyon.png)

**图 5**　任意子模型的示意图。左图为融合树：$a$ 与 $b$ 融合为中间态，再与 $c$ 融合为 $d$；右图为两个任意子的编织，交换产生拓扑相位。该图为概念示意，不表示具体模型的数值。

## 4. 模张量范畴与弦网

### 4.1 MTC 的公理结构

模张量范畴是描述二维有理共形场论与拓扑序的数学框架。一个 MTC 包含：

- 有限个简单对象（任意子类型）；
- 融合规则 $N_{ab}^c$ 与融合空间；
- 结合子（F 矩阵），满足五边形方程；
- 编织（R 矩阵），满足六边形方程；
- 对偶与量子维度；
- 模 S 矩阵与 T 矩阵，满足模群关系。

MTC 的模数据 $(S,T)$ 满足 Verlinde 公式，给出融合规则；因此融合与编织是同一结构的两个方面。拓扑纠缠熵 $\gamma=\log\mathcal{D}$ 是 MTC 的全局不变量。

### 4.2 弦网模型

Levin 与 Wen 提出弦网（string-net）模型 [8]：以弦的图形作为基态，通过局部投影算符实现拓扑序。弦网模型可以构造大量 MTC，包括环面码、Fibonacci 模型等。其基本思想是：拓扑序不是由局域自旋排列产生的，而是由弦网的“拓扑”产生的；低能激发是弦的端点（任意子），其融合与编织由弦网的局部规则决定。

弦网模型的重要性在于：

- 它给出了拓扑序的**微观哈密顿量**实现；
- 它表明 MTC 可以作为拓扑序的分类框架；
- 它连接了凝聚态物理、量子信息与范畴论。

但并非所有 MTC 都能由简单的弦网模型实现；一般分类仍依赖代数与数值方法。

## 5. 拓扑量子计算

### 5.1 编织门

拓扑量子计算利用非阿贝尔任意子的编织来实现量子门 [7]。其基本思想是：

- 把逻辑量子比特编码在拓扑简并子空间中；
- 通过编织任意子，使逻辑态经历由 $R$ 矩阵与 $F$ 矩阵决定的幺正变换；
- 由于门只依赖拓扑，局域扰动不会改变逻辑信息，从而提供拓扑保护。

### 5.2 通用性与局限

不同任意子模型的编织能力不同：

- **Fibonacci 任意子**：编织门可以近似实现通用量子门集（在相应模型与精度下）；
- **Ising 任意子**：编织门生成 Clifford 群，不能单独实现通用量子计算；需要额外资源（如 magic state）或非拓扑操作；
- **阿贝尔任意子**：编织只产生相位，不能实现非平凡量子门；但可用于拓扑量子存储或测量。

因此，“拓扑量子计算”不是单一方案，而是依赖具体任意子模型的资源理论。实验上，分数量子霍尔态、Majorana 零模、冷原子等平台都在探索非阿贝尔任意子，但实现通用拓扑量子计算仍面临巨大挑战。

### 5.3 拓扑纠缠熵与量子纠错

拓扑纠缠熵 $\gamma$ 与量子纠错码的编码能力有联系：$\mathcal{D}$ 越大，拓扑简并子空间越丰富，可编码的逻辑信息越多。但 $\gamma$ 本身不是纠错码的完整判据：不同的 MTC 可能有相同的 $\gamma$ 但不同的编码/编织性质。因此，$\gamma$ 是拓扑序的必要标志，而不是充分分类。

## 6. 与 TOE-SYLVA 的关系

TOE-SYLVA 主论文讨论“纠缠几何对偶”与“拓扑序/任意子”的联系 [9]。本笔记澄清两个容易混淆的概念：

- **全息纠缠熵**：$S_A = \mathrm{Area}(\gamma_A)/(4G_N)$，由体几何的极小曲面给出，通常满足面积律加量子修正；
- **拓扑纠缠熵**：$S_A = \alpha|\partial A| - \gamma + o(1)$，$\gamma=\log\mathcal{D}$ 是拓扑序的普适常数，与体几何无关。

二者都涉及“面积律加修正”，但物理来源不同：前者是全息对偶的几何公式，后者是二维拓扑序的全局不变量。在 TOE-SYLVA 的框架中，不应把 $\gamma$ 解释为 RT 公式的某个极限；它们属于不同的理论层次。

## 7. 结论

拓扑纠缠熵 $\gamma=\log\mathcal{D}$ 是拓扑序的普适标志，可以通过区域组合从基态纠缠熵中提取。任意子融合与编织由模张量范畴描述，弦网模型提供了微观实现，非阿贝尔任意子的编织是拓扑量子计算的基础。$\gamma$ 与全息纠缠熵描述不同物理，二者不应混淆。

## 致谢

感谢 TOE-SYLVA 合作组关于拓扑序与任意子模型的讨论。

## 数据可用性声明

本笔记不包含新的数值数据。图 5 为示意图，由 `scripts/generate_note_figures.py` 生成。

## 利益冲突声明

作者声明无利益冲突。

## 版本历史

| 版本 | 日期 | 变更内容 |
|---|---|---|
| v1.0 | 2026-12-25 | 初版：综述拓扑纠缠熵、任意子、MTC 与拓扑量子计算 |

## 参考文献

1. Wen X.-G. Quantum field theory of many-body systems. Oxford University Press (2004).
2. Kitaev A., Preskill J. Topological entanglement entropy. Phys. Rev. Lett. 96, 110404 (2006). arXiv:cond-mat/0512066.
3. Levin M., Wen X.-G. Detecting topological order in a ground state wave function. Phys. Rev. Lett. 96, 110405 (2006). arXiv:cond-mat/0510613.
4. Kitaev A. Y. Fault-tolerant quantum computation by anyons. Annals Phys. 303, 2–30 (2003). arXiv:quant-ph/9707021.
5. Kitaev A. Anyons in an exactly solved model and beyond. Annals Phys. 321, 2–111 (2006). arXiv:cond-mat/0506438.
6. Wang Z. Topological Quantum Computation. CBMS Regional Conference Series in Mathematics 112, AMS (2010). arXiv:1004.1979.
7. Nayak C., Simon S. H., Stern A., Freedman M., Das Sarma S. Non-Abelian anyons and topological quantum computation. Rev. Mod. Phys. 80, 1083–1159 (2008). arXiv:0707.1889.
8. Levin M. A., Wen X.-G. String-net condensation: a physical mechanism for topological phases. Phys. Rev. B 71, 045110 (2005). arXiv:cond-mat/0404617.
9. TOE-SYLVA Collaboration. TOE-SYLVA: A Unified Framework for Entanglement-Geometry Duality, Counting Geometry, and Holographic Spacetime. v2.4 (2026). `papers/TOE-SYLVA_Master_Academic.md`.
10. Flammia S. T., Hamma A., Hughes T. L., Wen X.-G. Topological entanglement entropy of a Z2 spin liquid and quantum error correction. arXiv:0909.3305 (2009).
