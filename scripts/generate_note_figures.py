#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_note_figures.py — 生成 TOE-SYLVA Technical Notes 系列配图

输出目录：papers/figures/notes/
  note1_complexity.png        全息复杂度：CV/CA 定性行为示意
  note2_amps.png              AMPS 火墙论证中的纠缠对示意
  note3_fuzzball.png          黑洞视界与毛球微观态示意
  note4_witten.png            Witten 图（体顶点 + 边界算符）示意
  note5_anyon.png             任意子融合树与编织示意
  note6_schwarzian.png        SYK/Schwarzian 两点函数示意

所有图均为示意图或标准公式的定性展示，不引入新的数值数据。
运行：python3 scripts/generate_note_figures.py
"""
from __future__ import annotations

import os
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle, Arc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "papers", "figures", "notes")
os.makedirs(OUT, exist_ok=True)
DPI = 220
C = {
    "navy": "#1F3A5F", "blue": "#2563EB", "teal": "#0D9488", "purple": "#7C3AED",
    "orange": "#EA580C", "gold": "#CA8A04", "red": "#DC2626", "gray": "#6B7280",
    "light": "#F3F4F6", "green": "#16A34A",
}


def setup():
    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["savefig.facecolor"] = "white"
    plt.rcParams["figure.facecolor"] = "white"


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", os.path.relpath(path, ROOT))


def note1():
    setup()
    fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.6))
    # (a) 定性复杂度增长
    ax = axes[0]
    t = np.linspace(0, 6, 400)
    cv = 0.6 * t + 0.5 * (1 - np.exp(-t / 0.8))
    ca = 0.55 * t + 0.8 * (1 - np.exp(-t / 1.1))
    ax.plot(t, cv, color=C["blue"], lw=2.4, label="CV：复杂度 = 体积")
    ax.plot(t, ca, color=C["orange"], lw=2.4, ls="--", label="CA：复杂度 = 作用量")
    ax.set_xlabel("时间（示意）")
    ax.set_ylabel("复杂度（示意）")
    ax.set_title("(a) 晚期线性增长：两种全息复杂度猜想")
    ax.set_xticks([]); ax.set_yticks([])
    ax.legend(frameon=False, fontsize=9, loc="upper left")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.text(0.98, 0.06, "仅示定性行为，非数值拟合", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=8.5, color=C["gray"])

    # (b) CV 切片与 CA 轮毂示意
    ax = axes[1]
    ax.set_xlim(-1.2, 1.2); ax.set_ylim(-1.0, 1.0); ax.axis("off")
    # 两个边界
    ax.plot([-0.95, -0.95], [-0.75, 0.75], color=C["navy"], lw=2.2)
    ax.plot([0.95, 0.95], [-0.75, 0.75], color=C["navy"], lw=2.2)
    ax.text(-0.95, 0.82, "边界 L", ha="center", fontsize=9, color=C["navy"])
    ax.text(0.95, 0.82, "边界 R", ha="center", fontsize=9, color=C["navy"])
    # 喉部
    th = np.linspace(-1, 1, 100)
    ax.plot(0.30 * np.sin(np.pi * th / 2), th * 0.7, color=C["gray"], lw=1.2, ls=":")
    ax.plot(-0.30 * np.sin(np.pi * th / 2), th * 0.7, color=C["gray"], lw=1.2, ls=":")
    # CV 切片
    ax.plot([-0.95, -0.30, 0.30, 0.95], [0.12, 0.12, 0.12, 0.12], color=C["blue"], lw=4, solid_capstyle="round")
    ax.text(0, 0.26, "CV 最大体积切片 $\\Sigma$", ha="center", fontsize=9.2, color=C["blue"])
    # CA 轮毂
    ax.add_patch(Polygon([[-0.95, -0.35], [0.95, -0.35], [0.30, 0.02], [-0.30, 0.02]],
                         closed=True, facecolor=C["orange"], alpha=0.25, edgecolor=C["orange"], lw=1.5))
    ax.text(0, -0.55, "CA：Wheeler–DeWitt 轮毂 $I_{WD}$", ha="center", fontsize=9.2, color=C["orange"])
    ax.set_title("(b) CV 切片与 CA 轮毂（几何示意）", fontsize=10.5)
    fig.suptitle("全息复杂度：CV 与 CA 猜想的定性比较", fontsize=12.5, fontweight="bold", y=1.02)
    save(fig, "note1_complexity.png")


def note2():
    setup()
    fig, ax = plt.subplots(figsize=(10.5, 5.2))
    ax.set_xlim(0, 10); ax.set_ylim(0, 6); ax.axis("off")
    boxes = {
        "R": (1.0, 3.9, "早期辐射 R\n（已逃逸）", C["blue"]),
        "B": (7.8, 3.9, "晚期辐射 B\n（视界外）", C["teal"]),
        "E": (7.8, 1.2, "伙伴模 E\n（视界内）", C["purple"]),
        "A": (4.4, 1.2, "内部区域 A", C["orange"]),
    }
    for key, (x, y, label, color) in boxes.items():
        ax.add_patch(FancyBboxPatch((x, y), 1.5, 0.9, boxstyle="round,pad=0.08,rounding_size=0.12",
                                    facecolor=color, alpha=0.15, edgecolor=color, lw=1.6))
        ax.text(x + 0.75, y + 0.45, label, ha="center", va="center", fontsize=9.5, color="#111827")
    # 视界
    ax.plot([6.6, 6.6], [0.6, 5.4], color=C["red"], lw=2.2, ls="--")
    ax.text(6.6, 5.55, "事件视界", ha="center", fontsize=9.2, color=C["red"])
    # 纠缠对：B-E 与 R-?
    ax.annotate("", xy=(7.8, 1.95), xytext=(7.8, 3.9),
                arrowprops=dict(arrowstyle="<->", color=C["purple"], lw=1.8))
    ax.text(8.1, 2.95, "B–E 最大纠缠\n（局域量子场论）", fontsize=8.8, color=C["purple"])
    # R 与 B 的纠缠（幺正性要求，跨视界示意）
    ax.annotate("", xy=(7.8, 4.35), xytext=(2.5, 4.35),
                arrowprops=dict(arrowstyle="<->", color=C["blue"], lw=1.6, ls=":"))
    ax.text(4.55, 4.58, "R–B 纠缠（幺正性要求）", fontsize=8.8, color=C["blue"], ha="center")
    # 火墙
    ax.plot([6.6, 6.6], [1.2, 2.1], color=C["red"], lw=6, alpha=0.6, solid_capstyle="round")
    ax.text(6.05, 2.38, "火墙？", fontsize=10.5, color=C["red"], fontweight="bold")
    ax.set_title("AMPS 火墙论证：R、B、E、A 的纠缠关系（示意）", fontsize=12.2, fontweight="bold")
    save(fig, "note2_amps.png")


def note3():
    setup()
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.8))
    for ax, title, kind in zip(axes, ["(a) 经典黑洞：视界与奇点", "(b) 毛球：无奇点的微观态"], ["bh", "fuzz"]):
        ax.set_xlim(-1.4, 1.4); ax.set_ylim(-1.4, 1.4); ax.axis("off"); ax.set_aspect("equal")
        ax.add_patch(Circle((0, 0), 1.0, facecolor="#E5E7EB" if kind == "bh" else "#D1FAE5",
                            edgecolor=C["navy"], lw=1.8, alpha=0.75))
        if kind == "bh":
            ax.add_patch(Circle((0, 0), 0.10, facecolor="black"))
            ax.text(0, 0.25, "奇点", ha="center", fontsize=8.8)
            ax.text(0, -1.25, "视界内：奇点", ha="center", fontsize=9.2, color=C["gray"])
        else:
            rng = np.random.default_rng(7)
            for _ in range(18):
                x = rng.uniform(-0.6, 0.6); y = rng.uniform(-0.6, 0.6)
                ax.plot([x, 0.0], [y, 0.0], color=C["teal"], lw=0.7, alpha=0.5)
                ax.scatter([x], [y], s=10, color=C["teal"], alpha=0.7)
            ax.text(0, -1.25, "毛球帽：弦/膜结构，无奇点", ha="center", fontsize=9.2, color=C["teal"])
        ax.plot(np.cos(np.linspace(0, 2 * np.pi, 100)), np.sin(np.linspace(0, 2 * np.pi, 100)),
                color=C["navy"], lw=1.6)
        ax.set_title(title, fontsize=10.5)
    fig.suptitle("黑洞微观态：从视界到毛球（几何示意）", fontsize=12.5, fontweight="bold", y=1.02)
    save(fig, "note3_fuzzball.png")


def note4():
    setup()
    fig, ax = plt.subplots(figsize=(9.5, 5.4))
    ax.set_xlim(-1.3, 1.3); ax.set_ylim(-1.2, 1.38); ax.axis("off"); ax.set_aspect("equal")
    # 边界圆
    th = np.linspace(0, 2 * np.pi, 200)
    ax.plot(np.cos(th), np.sin(th), color=C["navy"], lw=1.5, ls="--")
    ax.text(-0.98, 1.12, "边界 CFT", ha="left", fontsize=9.2, color=C["navy"])
    # 外部点
    pts = [(np.cos(a), np.sin(a)) for a in (np.deg2rad(210), np.deg2rad(330), np.deg2rad(90))]
    labels = ["$O_1(x_1)$", "$O_2(x_2)$", "$O_3(x_3)$"]
    for (x, y), lab in zip(pts, labels):
        ax.scatter([x], [y], s=60, color=C["red"], zorder=5)
        ax.text(1.18 * x, 1.18 * y, lab, ha="center", va="center", fontsize=9.5, color=C["red"])
    # 体顶点
    vx, vy = 0.0, -0.15
    ax.scatter([vx], [vy], s=110, color=C["orange"], zorder=5)
    ax.text(0.10, -0.58, "体顶点 $\\Phi(z)$", fontsize=9.5, color=C["orange"])
    # 传播子
    for (x, y) in pts:
        ax.plot([vx, x], [vy, y], color=C["teal"], lw=1.8)
    ax.text(0.05, 0.55, "体–边界传播子\n$K_\\Delta(z,x)$", fontsize=8.8, color=C["teal"], ha="left")
    ax.set_title("Witten 图：一个体顶点与三个边界算符（示意）", fontsize=12.2, fontweight="bold", pad=16)
    save(fig, "note4_witten.png")


def note5():
    setup()
    fig, axes = plt.subplots(1, 2, figsize=(10.8, 4.5))
    # (a) 融合树
    ax = axes[0]
    ax.set_xlim(0, 6); ax.set_ylim(0, 5); ax.axis("off")
    ax.plot([1, 1], [1.2, 2.2], color=C["navy"], lw=2)
    ax.plot([2, 2], [1.2, 2.2], color=C["navy"], lw=2)
    ax.plot([1, 1.5], [2.2, 2.8], color=C["navy"], lw=2)
    ax.plot([2, 1.5], [2.2, 2.8], color=C["navy"], lw=2)
    ax.scatter([1.5], [2.8], s=60, color=C["teal"], zorder=5)
    ax.plot([1.5, 1.5], [2.8, 3.6], color=C["navy"], lw=2)
    ax.plot([3.2, 3.2], [1.2, 3.6], color=C["navy"], lw=2)
    ax.scatter([2.35], [3.6], s=60, color=C["orange"], zorder=5)
    ax.plot([1.5, 3.2], [3.6, 3.6], color=C["navy"], lw=2)
    ax.plot([2.35, 2.35], [3.6, 4.3], color=C["navy"], lw=2)
    ax.text(0.8, 0.8, "$a$", fontsize=11); ax.text(1.9, 0.8, "$b$", fontsize=11)
    ax.text(3.0, 0.8, "$c$", fontsize=11); ax.text(2.45, 4.35, "$d$", fontsize=11)
    ax.text(1.55, 3.0, "$N_{ab}^{e}$", fontsize=9.5, color=C["teal"])
    ax.text(2.45, 3.8, "$N_{ec}^{d}$", fontsize=9.5, color=C["orange"])
    ax.set_title("(a) 任意子融合树", fontsize=10.5)

    # (b) 编织
    ax = axes[1]
    ax.set_xlim(0, 6); ax.set_ylim(0, 5); ax.axis("off")
    x = np.linspace(0.5, 5.5, 200)
    ax.plot(x, 2.6 + 0.7 * np.tanh((x - 2.2) / 0.25) * np.tanh((x - 3.8) / 0.25), color=C["blue"], lw=2.2)
    ax.plot(x, 2.6 - 0.7 * np.tanh((x - 2.2) / 0.25) * np.tanh((x - 3.8) / 0.25), color=C["red"], lw=2.2)
    ax.scatter([2.2], [2.6], s=40, color="white", edgecolor=C["gray"], zorder=6)
    ax.scatter([3.8], [2.6], s=40, color="white", edgecolor=C["gray"], zorder=6)
    ax.text(0.4, 3.6, "任意子 1", fontsize=9.2, color=C["blue"])
    ax.text(0.4, 1.4, "任意子 2", fontsize=9.2, color=C["red"])
    ax.text(3.0, 4.2, "交换算符 $R_{ab}$", ha="center", fontsize=9.8, color=C["purple"])
    ax.set_title("(b) 编织与拓扑相位", fontsize=10.5)
    fig.suptitle("任意子模型：融合规则与编织（示意）", fontsize=12.5, fontweight="bold", y=1.02)
    save(fig, "note5_anyon.png")


def note6():
    setup()
    fig, ax = plt.subplots(figsize=(8.8, 4.8))
    tau = np.linspace(-1, 1, 800)
    tau = tau[np.abs(tau) > 0.02]
    G = np.sign(tau) / np.sqrt(np.abs(tau))
    ax.plot(tau[tau > 0], G[tau > 0], color=C["blue"], lw=2.2, label=r"$G(\tau)\propto \mathrm{sgn}(\tau)/|\tau|^{1/2}$")
    ax.plot(tau[tau < 0], G[tau < 0], color=C["blue"], lw=2.2)
    ax.axhline(0, color=C["gray"], lw=0.8)
    ax.axvline(0, color=C["gray"], lw=0.8)
    ax.set_xlim(-1, 1); ax.set_ylim(-4.5, 4.5)
    ax.set_xlabel("虚时间 $\\tau$")
    ax.set_ylabel("$G(\\tau)$（任意单位）")
    ax.set_title("SYK 共形极限两点函数（$\\Delta=1/4$，示意）", fontsize=12.2, fontweight="bold")
    ax.legend(frameon=False, fontsize=9)
    ax.grid(alpha=0.25)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "note6_schwarzian.png")


def main():
    note1(); note2(); note3(); note4(); note5(); note6()


if __name__ == "__main__":
    main()
