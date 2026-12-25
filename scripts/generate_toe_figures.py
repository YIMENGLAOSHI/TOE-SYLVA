#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
generate_toe_figures.py — 生成 TOE-SYLVA 主论文配图（中英文双语，含三维立体图）

输出目录：papers/figures/toe/
  fig1_framework_{cn,en}.png        三维等轴测分层框架图（示意）
  fig2_page_curve_{cn,en}.png       Page 曲线 + 量子岛示意（公式 2.3/2.4）
  fig3_wormhole_{cn,en}.png         ER=EPR 爱因斯坦-罗森桥三维嵌入图（Flamm 抛物面）
  fig4_topology_{cn,en}.png         Haldane 模型 Berry 曲率三维曲面 + Kitaev 链
  fig5_counting_{cn,en}.png         三维杨图（晶体熔化）+ 五次流形 GW 不变量
  fig6_spectral_curve_{cn,en}.png   拓扑递归谱曲线的环面三维模型
  fig7_validation_{cn,en}.png       实证检验汇总（M87* 阴影 / 吻合度）
  fig8_roadmap_{cn,en}.png          可检验预言时间线

所有数值均来自论文正文（式 2.3/2.4、5.5、6.7、8.1、9.2），未引入新数据；
示意图在图注中明确标注。运行：python3 scripts/generate_toe_figures.py
"""
from __future__ import annotations

import os
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, Polygon, Rectangle, Wedge
from matplotlib import cm
from mpl_toolkits.mplot3d import Axes3D  # noqa: F401

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "papers", "figures", "toe")
os.makedirs(OUT, exist_ok=True)

DPI = 220
C = {
    "navy": "#1F3A5F", "blue": "#2563EB", "teal": "#0D9488", "purple": "#7C3AED",
    "orange": "#EA580C", "gold": "#CA8A04", "red": "#DC2626", "gray": "#6B7280",
    "light": "#F3F4F6", "green": "#16A34A",
}


def setup(lang):
    if lang == "cn":
        plt.rcParams["font.family"] = "sans-serif"
        plt.rcParams["font.sans-serif"] = ["Noto Sans CJK SC", "DejaVu Sans"]
    else:
        plt.rcParams["font.family"] = "sans-serif"
        plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["savefig.facecolor"] = "white"
    plt.rcParams["figure.facecolor"] = "white"


def T(lang, zh, en):
    return zh if lang == "cn" else en


def save(fig, name):
    path = os.path.join(OUT, name)
    fig.savefig(path, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", os.path.relpath(path, ROOT))


# ----------------------------------------------------------------------------
# Fig 1 — 三维等轴测分层框架图
# ----------------------------------------------------------------------------
def fig1(lang):
    setup(lang)
    fig, ax = plt.subplots(figsize=(11.5, 7.2))
    ax.set_aspect("equal")
    ax.axis("off")

    def iso(x, y, z):
        return (x - y) * 0.866, (x + y) * 0.5 + z

    layers = [
        (T(lang, "形式化底座：Lean 4 / mathlib4 · 零 sorry · 公理登记", "Formal base: Lean 4 / mathlib4 · zero sorry · axiom registry"), "#6B7280"),
        (T(lang, "量子信息与纠错：表面码 · 全息重构 · 纠缠楔", "Quantum information: surface codes · holographic reconstruction"), "#2563EB"),
        (T(lang, "全息与量子引力：岛公式 · Page 曲线 · ER=EPR", "Holography & quantum gravity: islands · Page curve · ER=EPR"), "#0D9488"),
        (T(lang, "弦论与 AdS/CFT：Polyakov · SYK · AdS$_2$/CFT$_1$", "Strings & AdS/CFT: Polyakov · SYK · AdS$_2$/CFT$_1$"), "#7C3AED"),
        (T(lang, "拓扑物态：Chern 数 · Kitaev 链 · Majorana 编织", "Topological matter: Chern number · Kitaev chain · Majorana braiding"), "#EA580C"),
        (T(lang, "计数几何：GW · DT · GV · 热带几何 · 镜像对称", "Counting geometry: GW · DT · GV · tropical · mirror symmetry"), "#CA8A04"),
        (T(lang, "可积层级：KdV/KP · 拓扑递归 · 矩阵模型", "Integrable hierarchy: KdV/KP · topological recursion · matrix models"), "#DC2626"),
    ]
    dx, dy, dz, gap = 4.2, 2.2, 0.34, 0.30
    for i, (label, color) in enumerate(layers):
        z0 = i * (dz + gap)
        x0, y0 = 0.0, 0.0
        top = [iso(x0, y0, z0 + dz), iso(x0 + dx, y0, z0 + dz), iso(x0 + dx, y0 + dy, z0 + dz), iso(x0, y0 + dy, z0 + dz)]
        front = [iso(x0, y0, z0), iso(x0 + dx, y0, z0), iso(x0 + dx, y0, z0 + dz), iso(x0, y0, z0 + dz)]
        side = [iso(x0 + dx, y0, z0), iso(x0 + dx, y0 + dy, z0), iso(x0 + dx, y0 + dy, z0 + dz), iso(x0 + dx, y0, z0 + dz)]
        ax.add_patch(Polygon(front, closed=True, facecolor=color, edgecolor="white", linewidth=0.8, alpha=0.95))
        ax.add_patch(Polygon(side, closed=True, facecolor=color, edgecolor="white", linewidth=0.8, alpha=0.72))
        ax.add_patch(Polygon(top, closed=True, facecolor=color, edgecolor="white", linewidth=0.8, alpha=1.0))
        # 层号
        cx, cy = iso(x0 + 0.28, y0 + dy * 0.5, z0 + dz * 0.55)
        ax.text(cx, cy, f"L{i}", color="white", fontsize=10, fontweight="bold", ha="center", va="center")
        # 右侧标签
        rx, ry = iso(x0 + dx + 0.15, y0 + dy * 0.15, z0 + dz * 0.55)
        ax.annotate(label, xy=(rx, ry), xytext=(rx + 1.0, ry - 0.05),
                    fontsize=9.2, va="center", ha="left", color="#111827",
                    arrowprops=dict(arrowstyle="-", color="#9CA3AF", lw=0.9))

    # 顶部主方程横幅（放在最高层顶面之上，避免遮挡）
    top_face_y = (dx + dy) * 0.5 + (len(layers) - 1) * (dz + gap) + dz
    ztop = top_face_y + 0.42
    cx = iso(dx / 2, dy / 2, 0.0)[0]
    half = 3.35
    ax.add_patch(Rectangle((cx - half, ztop), 2 * half, 1.05, facecolor=C["navy"], edgecolor="none", zorder=5))
    ax.text(cx, ztop + 0.52,
            r"$S_{\mathrm{BH}}=\log Z_{\mathrm{DT}}=\sum_{g=0}^{\infty}\lambda^{2g-2}F_g=\mathrm{Tr}_{\mathcal{H}_{\mathrm{BPS}}}\,e^{-\beta H}$",
            color="white", fontsize=10.5, ha="center", va="center", zorder=6)

    ax.text(0.5, -0.75,
            T(lang, "TOE-SYLVA 统一框架：七个理论层级共用一条主方程（三维等轴测示意）",
              "TOE-SYLVA unified framework: seven theory layers share one master equation (isometric schematic)"),
            fontsize=12.5, fontweight="bold", ha="left")
    ax.set_xlim(-2.6, 6.6)
    ax.set_ylim(-1.2, ztop + 1.5)
    save(fig, f"fig1_framework_{lang}.png")


# ----------------------------------------------------------------------------
# Fig 2 — Page 曲线 + 量子岛示意
# ----------------------------------------------------------------------------
def fig2(lang):
    setup(lang)
    fig = plt.figure(figsize=(11.5, 5.0))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.55, 1.0], wspace=0.28)

    # (a) Page curve
    ax = fig.add_subplot(gs[0, 0])
    t = np.linspace(0, 2.0, 600)
    tP = 1.0
    S_BH = 1.0
    S_hawking = S_BH * (1 - np.exp(-t / 0.55))
    S_page = np.where(t <= tP, S_BH * np.sin(np.pi / 2 * t / tP),
                      S_BH * (1 - 0.96 * (1 - np.exp(-(t - tP) / 0.35))))
    ax.plot(t, S_hawking, "--", color=C["orange"], lw=2.2, label=T(lang, "半经典霍金曲线（信息丢失）", "Semiclassical Hawking curve (info loss)"))
    ax.plot(t, S_page, "-", color=C["blue"], lw=2.8, label=T(lang, "幺正 Page 曲线（岛公式）", "Unitary Page curve (island formula)"))
    ax.fill_between(t, S_page, S_hawking, where=(t > tP), color=C["blue"], alpha=0.10)
    ax.axvline(tP, color=C["gray"], ls=":", lw=1.2)
    ax.axhline(S_BH, color=C["gray"], ls=":", lw=1.0)
    ax.scatter([tP], [S_BH], color=C["red"], zorder=5, s=45)
    ax.annotate(T(lang, "Page 时间 $t_{\\mathrm{Page}}$", "Page time $t_{\\mathrm{Page}}$"),
                xy=(tP, S_BH), xytext=(tP + 0.12, 0.80), fontsize=9.5,
                arrowprops=dict(arrowstyle="->", color=C["red"], lw=1.2))
    ax.text(1.50, 0.56, T(lang, "量子岛贡献\n恢复幺正性", "Island contribution\nrestores unitarity"),
            fontsize=9.5, color=C["blue"], ha="center")
    ax.set_xlabel(T(lang, "时间 $t$（以 $t_{\\mathrm{Page}}$ 为单位）", "Time $t$ (in units of $t_{\\mathrm{Page}}$)"))
    ax.set_ylabel(r"$S_R(t)$  （以 $S_{\mathrm{BH}}$ 为单位）" if lang == "cn" else r"$S_R(t)$ (in units of $S_{\mathrm{BH}}$)")
    ax.set_title(T(lang, "(a) Page 曲线：式 (2.3)", "(a) Page curve: Eq. (2.3)"), fontsize=11)
    ax.set_xlim(0, 2.0); ax.set_ylim(0, 1.12)
    ax.legend(fontsize=8.6, loc="lower right", frameon=False)
    ax.grid(alpha=0.25)

    # (b) island schematic
    ax2 = fig.add_subplot(gs[0, 1])
    ax2.set_aspect("equal"); ax2.axis("off")
    ax2.set_xlim(0, 10); ax2.set_ylim(0, 8.2)
    # 辐射区 R
    ax2.add_patch(Wedge((5, 4), 3.7, 20, 160, width=1.1, facecolor=C["gold"], alpha=0.35, edgecolor=C["gold"], lw=1.2))
    ax2.text(5, 7.55, T(lang, "辐射区 $R$", "Radiation region $R$"), ha="center", fontsize=10, color="#92400E")
    # 黑洞
    ax2.add_patch(Circle((5, 4), 1.55, facecolor="#111827", edgecolor="none"))
    ax2.text(5, 4, T(lang, "黑洞", "BH"), color="white", ha="center", va="center", fontsize=10, fontweight="bold")
    # 岛 χ
    ax2.add_patch(Wedge((5, 4), 2.35, 195, 345, width=0.55, facecolor=C["teal"], alpha=0.75, edgecolor=C["teal"]))
    ax2.text(5, 1.35, T(lang, "岛 $\\chi$", "Island $\\chi$"), ha="center", fontsize=10, color=C["teal"], fontweight="bold")
    # RT 面
    ax2.plot([2.65, 2.65], [3.0, 5.0], color=C["red"], lw=2.4, ls="--")
    ax2.plot([7.35, 7.35], [3.0, 5.0], color=C["red"], lw=2.4, ls="--")
    ax2.text(1.55, 4.0, T(lang, "RT 面\n$\\partial\\chi$", "RT surface\n$\\partial\\chi$"), ha="center", va="center", fontsize=9, color=C["red"])
    ax2.set_title(T(lang, "(b) 量子岛公式：式 (2.4)（示意）", "(b) Island formula: Eq. (2.4) (schematic)"), fontsize=11)
    ax2.text(5, 0.35,
             r"$S(R)=\min_{\chi}\left[\frac{\mathrm{Area}(\partial\chi)}{4G_N}+S_{\mathrm{semi}}(R\cup\chi)\right]$",
             ha="center", fontsize=10.5)
    fig.suptitle(T(lang, "黑洞信息悖论的幺正解决：Page 曲线与量子岛", "Unitary resolution of the black-hole information paradox: Page curve and quantum islands"),
                 fontsize=12.5, fontweight="bold", y=1.02)
    save(fig, f"fig2_page_curve_{lang}.png")


# ----------------------------------------------------------------------------
# Fig 3 — ER=EPR 三维嵌入图（Flamm 抛物面）
# ----------------------------------------------------------------------------
def fig3(lang):
    setup(lang)
    fig = plt.figure(figsize=(9.6, 7.2))
    ax = fig.add_subplot(111, projection="3d")
    u = np.linspace(0, 2 * np.pi, 160)
    z = np.linspace(-2.4, 2.4, 140)
    U, Z = np.meshgrid(u, z)
    r = np.sqrt(0.75 ** 2 + Z ** 2)
    X = r * np.cos(U)
    Y = r * np.sin(U)
    norm = (Z - Z.min()) / (Z.max() - Z.min())
    colors = cm.coolwarm(norm)
    ax.plot_surface(X, Y, Z, facecolors=colors, rstride=2, cstride=2, linewidth=0,
                    antialiased=True, alpha=0.90, shade=False)
    # 两个渐近边界
    for zz, label in ((2.4, T(lang, "边界 CFT$_L$", "Boundary CFT$_L$")), (-2.4, T(lang, "边界 CFT$_R$", "Boundary CFT$_R$"))):
        rr = np.sqrt(0.75 ** 2 + zz ** 2)
        ax.plot(rr * np.cos(u), rr * np.sin(u), np.full_like(u, zz), color="#111827", lw=2.2)
        ax.text(rr * 1.15, 0, zz, label, fontsize=11, fontweight="bold", color="#111827")
    ax.text(0, 0, 0.05, T(lang, "虫洞喉部\n$r_h=\\sqrt{2GM\\ell}$", "Wormhole throat"), ha="center", va="center",
            fontsize=10, color="#111827", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", facecolor="white", alpha=0.75, edgecolor="none"))
    ax.set_title(T(lang, "ER = EPR：纠缠黑洞对的爱因斯坦–罗森桥三维嵌入（Flamm 抛物面，示意）",
                    "ER = EPR: 3D embedding of the Einstein–Rosen bridge (Flamm paraboloid, schematic)"),
                 fontsize=12, fontweight="bold", pad=12)
    ax.set_xlabel("x"); ax.set_ylabel("y"); ax.set_zlabel(T(lang, "径向坐标 z", "radial coordinate z"))
    ax.view_init(elev=16, azim=-62)
    ax.set_box_aspect((1, 1, 1.25))
    ax.grid(False)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([-2, 0, 2])
    ax.text2D(0.38, 0.02, r"$|\mathrm{ER}\rangle=\frac{1}{\sqrt{Z}}\sum_{g}e^{-I[g]/2\hbar}|g\rangle\equiv|\mathrm{EPR}\rangle$",
              transform=ax.transAxes, ha="center", fontsize=10.5, color="#111827")
    ax.text2D(0.74, 0.02, T(lang, "（式 2.5）", "(Eq. 2.5)"), transform=ax.transAxes, ha="left", fontsize=10.5, color="#111827")
    save(fig, f"fig3_wormhole_{lang}.png")


# ----------------------------------------------------------------------------
# Fig 4 — Haldane Berry 曲率三维曲面 + Kitaev 链
# ----------------------------------------------------------------------------
def haldane_berry(n=160, t1=1.0, t2=0.3, phi=np.pi / 2, M=1.0):
    k = np.linspace(-np.pi, np.pi, n)
    KX, KY = np.meshgrid(k, k)
    delta = [(1.0, 0.0), (-0.5, np.sqrt(3) / 2), (-0.5, -np.sqrt(3) / 2)]
    b = [(0.0, 1.0), (-np.sqrt(3) / 2, -0.5), (np.sqrt(3) / 2, -0.5)]
    dx = sum(np.cos(KX * a + KY * c) for a, c in delta) * t1
    dy = sum(np.sin(KX * a + KY * c) for a, c in delta) * t1
    dz = M + 2 * t2 * np.sin(phi) * sum(np.sin(KX * a + KY * c) for a, c in b)
    d = np.stack([dx, dy, dz], axis=-1)
    dk = k[1] - k[0]
    ddx = np.gradient(d, dk, axis=1)
    ddy = np.gradient(d, dk, axis=0)
    cross = np.cross(ddx, ddy)
    num = 0.5 * np.sum(d * cross, axis=-1)
    den = np.sum(d * d, axis=-1) ** 1.5 + 1e-9
    return KX, KY, num / den


def fig4(lang):
    setup(lang)
    fig = plt.figure(figsize=(12.2, 5.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.25, 1.0], wspace=0.18)

    ax = fig.add_subplot(gs[0, 0], projection="3d")
    KX, KY, omega = haldane_berry()
    omega = np.clip(omega, 0, 12)
    ax.plot_surface(KX, KY, omega, cmap="viridis", rstride=2, cstride=2, linewidth=0, antialiased=True, alpha=0.95)
    ax.set_zlim(0, 12)
    ax.set_title(T(lang, "(a) Haldane 模型 Berry 曲率 $\\Omega_z(\\mathbf{k})$（$C=1$）",
                    "(a) Berry curvature $\\Omega_z(\\mathbf{k})$ of the Haldane model ($C=1$)"), fontsize=10.5, pad=8)
    ax.set_xlabel(r"$k_x$"); ax.set_ylabel(r"$k_y$"); ax.set_zlabel(r"$\Omega_z$")
    ax.view_init(elev=32, azim=-55)
    ax.set_xticks([-np.pi, 0, np.pi]); ax.set_xticklabels([r"$-\pi$", "0", r"$\pi$"], fontsize=8)
    ax.set_yticks([-np.pi, 0, np.pi]); ax.set_yticklabels([r"$-\pi$", "0", r"$\pi$"], fontsize=8)
    ax.tick_params(axis="z", labelsize=8)

    ax2 = fig.add_subplot(gs[0, 1])
    ax2.axis("off"); ax2.set_xlim(0, 12); ax2.set_ylim(0, 7)
    N = 8
    xs = np.linspace(1.2, 10.8, N)
    y = 4.0
    ax2.plot([0.7, 11.3], [y, y], color="#D1D5DB", lw=1.0, zorder=0)
    for i, x in enumerate(xs):
        ax2.add_patch(Circle((x, y), 0.36, facecolor="white", edgecolor=C["navy"], lw=1.8, zorder=3))
        ax2.text(x, y, str(i + 1), ha="center", va="center", fontsize=8.5, zorder=4)
    # 原胞配对 (1,2),(3,4)... 强键
    for i in range(0, N, 2):
        ax2.plot([xs[i] + 0.36, xs[i + 1] - 0.36], [y, y], color=C["blue"], lw=3.2, zorder=1)
    # Majorana 端点
    ax2.add_patch(Circle((xs[0] - 0.62, y), 0.30, facecolor=C["red"], edgecolor="none", zorder=5))
    ax2.add_patch(Circle((xs[-1] + 0.62, y), 0.30, facecolor=C["red"], edgecolor="none", zorder=5))
    ax2.text(xs[0] - 0.62, y - 0.85, r"$\gamma_1$", ha="center", fontsize=12, color=C["red"])
    ax2.text(xs[-1] + 0.62, y - 0.85, r"$\gamma_{2N}$", ha="center", fontsize=12, color=C["red"])
    ax2.text(xs[0] - 0.62, y + 0.75, T(lang, "Majorana\n零能模", "Majorana\nzero mode"), ha="center", fontsize=8.5, color=C["red"])
    ax2.text(xs[-1] + 0.62, y + 0.75, T(lang, "Majorana\n零能模", "Majorana\nzero mode"), ha="center", fontsize=8.5, color=C["red"])
    ax2.text(6.0, 1.35,
             r"$H=-\mu\sum_j c_j^\dagger c_j-\sum_j\left(t\,c_j^\dagger c_{j+1}+\Delta\,c_j c_{j+1}+\mathrm{h.c.}\right)$",
             ha="center", fontsize=9.5)
    ax2.text(6.0, 0.45, T(lang, "拓扑相 |μ| < 2|t|：两端各出现一个 Majorana 零能模（式 4.6–4.7）",
                          "Topological phase |μ| < 2|t|: one Majorana zero mode at each end (Eqs. 4.6–4.7)"),
             ha="center", fontsize=8.8, color="#374151")
    ax2.set_title(T(lang, "(b) Kitaev 链与 Majorana 零能模（示意）", "(b) Kitaev chain and Majorana zero modes (schematic)"), fontsize=10.5)
    fig.suptitle(T(lang, "拓扑物态：动量空间拓扑不变量与实空间端点模", "Topological matter: momentum-space invariant and real-space edge modes"),
                 fontsize=12.5, fontweight="bold", y=1.02)
    save(fig, f"fig4_topology_{lang}.png")


# ----------------------------------------------------------------------------
# Fig 5 — 三维杨图 + 五次流形 GW 不变量
# ----------------------------------------------------------------------------
def fig5(lang):
    setup(lang)
    fig = plt.figure(figsize=(12.0, 5.2))
    gs = fig.add_gridspec(1, 2, width_ratios=[1.15, 1.0], wspace=0.22)

    ax = fig.add_subplot(gs[0, 0], projection="3d")
    m, H = 7, 6
    heights = np.zeros((m, m), dtype=int)
    for i in range(m):
        for j in range(m):
            heights[i, j] = max(0, int(round(H * (1 - (i / m) ** 1.3) * (1 - (j / m) ** 1.3))))
    vox = np.zeros((m, m, H), dtype=bool)
    for i in range(m):
        for j in range(m):
            vox[i, j, : heights[i, j]] = True
    col = cm.YlOrBr(np.linspace(0.35, 0.95, H))
    fc = np.zeros(vox.shape + (4,))
    for k in range(H):
        fc[:, :, k, :] = col[k]
    ax.voxels(vox, facecolors=fc, edgecolor="#92400E", linewidth=0.25, alpha=0.95)
    ax.set_title(T(lang, "(a) 晶体熔化：三维杨图 $\\pi$（平面分割）", "(a) Crystal melting: 3D Young diagram $\\pi$ (plane partition)"),
                 fontsize=10.5, pad=6)
    ax.set_xlabel("i"); ax.set_ylabel("j")
    ax.view_init(elev=28, azim=-48)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([])
    ax.text2D(0.36, 0.01, r"$Z_{\mathrm{DT}}=\sum_{\pi}q^{|\pi|}=\prod_{n=1}^{\infty}(1-q^n)^{-n}$",
              transform=ax.transAxes, ha="center", fontsize=10)
    ax.text2D(0.66, 0.01, T(lang, "（式 6.7）", "(Eq. 6.7)"), transform=ax.transAxes, ha="left", fontsize=10)

    ax2 = fig.add_subplot(gs[0, 1])
    d = np.arange(1, 6)
    N = np.array([2875, 609250, 317206375, 242467530000, 229305888887625], dtype=float)
    logN = np.log10(N)
    bars = ax2.bar(d, logN, color=[C["navy"], C["blue"], C["teal"], C["purple"], C["red"]], width=0.62, alpha=0.9)
    for x, v, n in zip(d, logN, N):
        ax2.text(x, v + 0.25, f"{int(n):,}", ha="center", fontsize=7.6, rotation=0)
    ax2.set_xticks(d); ax2.set_xticklabels([f"d={i}" for i in d])
    ax2.set_ylabel(r"$\log_{10} N_d$")
    ax2.set_ylim(0, 17.5)
    ax2.set_title(T(lang, "(b) 五次三维流形 GW 不变量 $N_d$（式 5.5）", "(b) GW invariants $N_d$ of the quintic threefold (Eq. 5.5)"),
                  fontsize=10.5)
    ax2.grid(axis="y", alpha=0.25)
    fig.suptitle(T(lang, "计数几何：DT 晶体熔化模型与 GW 曲线计数", "Counting geometry: DT crystal melting and GW curve counting"),
                 fontsize=12.5, fontweight="bold", y=1.02)
    save(fig, f"fig5_counting_{lang}.png")


# ----------------------------------------------------------------------------
# Fig 6 — 拓扑递归谱曲线的环面三维模型
# ----------------------------------------------------------------------------
def fig6(lang):
    setup(lang)
    fig = plt.figure(figsize=(9.6, 7.0))
    ax = fig.add_subplot(111, projection="3d")
    ax.computed_zorder = False
    R, r = 2.0, 0.85
    u = np.linspace(0, 2 * np.pi, 160)
    v = np.linspace(0, 2 * np.pi, 90)
    U, V = np.meshgrid(u, v)
    X = (R + r * np.cos(V)) * np.cos(U)
    Y = (R + r * np.cos(V)) * np.sin(U)
    Z = r * np.sin(V)
    ax.plot_surface(X, Y, Z, cmap="plasma", rstride=3, cstride=3, linewidth=0, antialiased=True, alpha=0.72, zorder=1)
    # A 环（外赤道）
    ua = np.linspace(0, 2 * np.pi, 300)
    ax.plot((R + r + 0.04) * np.cos(ua), (R + r + 0.04) * np.sin(ua), np.zeros_like(ua), color="#111827", lw=3.4, zorder=10)
    # B 环（经线）
    vb = np.linspace(0, 2 * np.pi, 300)
    ax.plot(R + (r + 0.04) * np.cos(vb), np.full_like(vb, -0.06), (r + 0.04) * np.sin(vb), color="#111827", lw=3.4, ls="--", zorder=10)
    ax.text2D(0.03, 0.90, T(lang, "——  A 环（外赤道）", "——  A-cycle (outer equator)"), transform=ax.transAxes, fontsize=10)
    ax.text2D(0.03, 0.84, T(lang, "- -  B 环（经线）", "- -  B-cycle (meridian)"), transform=ax.transAxes, fontsize=10)
    ax.set_title(T(lang, "拓扑递归的谱曲线：椭圆曲线 $y^2=(x^2-1)(x^2-4)$ 的环面三维模型",
                    "Spectral curve of topological recursion: 3D torus model of the elliptic curve $y^2=(x^2-1)(x^2-4)$"),
                 fontsize=11.5, fontweight="bold", pad=10)
    ax.set_xlabel("x"); ax.set_ylabel("y")
    ax.view_init(elev=28, azim=40)
    ax.set_box_aspect((1, 1, 0.42))
    ax.grid(False)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_zticks([])
    ax.text2D(0.38, 0.02,
              r"$W_{g,n}(z_1,\ldots,z_n)=\sum_{z\in\mathrm{Ram}(x)}\mathrm{Res}\,K(z_1,z)\left[W_{g-1,n+1}+\sum W_{g_1}W_{g_2}\right]$",
              transform=ax.transAxes, ha="center", fontsize=9.5)
    ax.text2D(0.83, 0.02, T(lang, "（式 6.12）", "(Eq. 6.12)"), transform=ax.transAxes, ha="left", fontsize=9.5)
    save(fig, f"fig6_spectral_curve_{lang}.png")


# ----------------------------------------------------------------------------
# Fig 7 — 实证检验汇总
# ----------------------------------------------------------------------------
def fig7(lang):
    setup(lang)
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.8, 4.6), gridspec_kw={"width_ratios": [1.0, 1.25], "wspace": 0.32})

    # (a) M87* shadow
    labels = [T(lang, "广义相对论", "General relativity"), T(lang, "TOE-SYLVA", "TOE-SYLVA"), T(lang, "EHT 观测", "EHT observation")]
    vals = [42.0, 43.4, 42.0]
    errs = [0.0, 0.0, 3.0]
    cols = [C["gray"], C["red"], C["navy"]]
    x = np.arange(3)
    ax1.bar(x, vals, yerr=errs, capsize=5, color=cols, width=0.6, alpha=0.9,
            error_kw=dict(ecolor="#111827", lw=1.6))
    for xi, v in zip(x, vals):
        ax1.text(xi, v + (3.6 if xi == 2 else 1.2), f"{v:.1f}", ha="center", fontsize=9.5)
    ax1.set_xticks(x); ax1.set_xticklabels(labels, fontsize=8.8)
    ax1.set_ylabel(r"$\mu$as")
    ax1.set_ylim(0, 52)
    ax1.set_title(T(lang, "(a) M87* 阴影直径：预言 +3.3%（1σ 内）", "(a) M87* shadow diameter: +3.3% prediction (within 1σ)"), fontsize=10.3)
    ax1.grid(axis="y", alpha=0.25)

    # (b) agreement
    names = [T(lang, "M87* 阴影", "M87* shadow"), T(lang, "ER=EPR 解码", "ER=EPR decoding"),
             T(lang, "SYK 随机矩阵", "SYK RMT"), T(lang, "贫瘠高原斜率", "Barren plateau slope")]
    agree = [97, 94, 82, 99]
    y = np.arange(len(names))[::-1]
    ax2.barh(y, agree, color=[C["red"], C["blue"], C["teal"], C["purple"]], alpha=0.88, height=0.58)
    for yi, a in zip(y, agree):
        ax2.text(a + 1.5, yi, f"{a}%", va="center", fontsize=9.5)
    ax2.set_yticks(y); ax2.set_yticklabels(names, fontsize=9)
    ax2.set_xlim(0, 112); ax2.set_xlabel(T(lang, "理论–实验吻合度（%）", "Theory–experiment agreement (%)"))
    ax2.set_title(T(lang, "(b) 实证检验汇总（式 8.1）", "(b) Empirical validation summary (Eq. 8.1)"), fontsize=10.3)
    ax2.grid(axis="x", alpha=0.25)

    fig.suptitle(T(lang, "TOE-SYLVA 的实证检验：EHT、IBM 量子硬件与冷原子模拟器",
                    "Empirical tests of TOE-SYLVA: EHT, IBM quantum hardware, and cold-atom simulators"),
                 fontsize=12.5, fontweight="bold", y=1.03)
    save(fig, f"fig7_validation_{lang}.png")


# ----------------------------------------------------------------------------
# Fig 8 — 可检验预言时间线
# ----------------------------------------------------------------------------
def fig8(lang):
    setup(lang)
    fig, ax = plt.subplots(figsize=(11.2, 4.9))
    items = [
        (T(lang, "Sgr A* 波纹振幅 $1.7\\pm0.4\\ \\mu$as（ngEHT）", "Sgr A* ripple amplitude $1.7\\pm0.4\\ \\mu$as (ngEHT)"), 2027, 2028, C["red"]),
        (T(lang, "SYK 复本虫洞信号（IBM 1000 比特）", "SYK replica-wormhole signal (IBM 1000 qubits)"), 2027, 2028, C["blue"]),
        (T(lang, "早期宇宙光谱峰（JWST z=10–15）", "Early-universe spectral peak (JWST z=10–15)"), 2028, 2029, C["teal"]),
        (T(lang, "拓扑量子比特扩展至 1024 比特（Sylva-Q2）", "Topological qubits to 1024 (Sylva-Q2)"), 2028, 2029, C["purple"]),
        (T(lang, "阿尔茨海默 DNEI 生物标志物（NMPA）", "Alzheimer's DNEI biomarker (NMPA)"), 2029, 2030, C["orange"]),
    ]
    for i, (label, start, end, color) in enumerate(items):
        y = len(items) - i - 1
        ax.barh(y, end - start, left=start, height=0.5, color=color, alpha=0.88)
        ax.text(start + (end - start) / 2, y, f"{start}–{end}", ha="center", va="center", color="white", fontsize=8.6, fontweight="bold")
    ax.set_yticks(range(len(items))[::-1])
    ax.set_yticklabels([it[0] for it in items], fontsize=9.2)
    ax.set_xlim(2026.5, 2031.0)
    ax.set_xticks(range(2027, 2031))
    ax.set_xlabel(T(lang, "年份（自 2026 年起的检验窗口）", "Year (test window from 2026)"))
    ax.set_title(T(lang, "TOE-SYLVA 可检验预言与检验时间尺度（式 9.2）", "Falsifiable predictions and test horizons of TOE-SYLVA (Eq. 9.2)"),
                 fontsize=12, fontweight="bold")
    ax.grid(axis="x", alpha=0.25)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, f"fig8_roadmap_{lang}.png")


def main():
    for lang in ("cn", "en"):
        fig1(lang); fig2(lang); fig3(lang); fig4(lang)
        fig5(lang); fig6(lang); fig7(lang); fig8(lang)


if __name__ == "__main__":
    main()
