#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TOE-SYLVA main-paper figure pipeline (ClawsGO-style reproducible packages,
publication-grade styling replicating the repo's recent journal-paper figures).

Style target = "Classic Academic Rigor" observed in papers/computational_complexity
and papers/condensed_matter figures:
  * sans-serif typography, hierarchical sizes, bold in-figure titles
  * closed spines on all four sides, outward ticks, minor ticks on log axes
  * light-gray grid, thick lines (>=2pt), large solid markers
  * framed legends with white background in empty regions
  * dashed reference lines + threshold/formula annotations
  * LaTeX math in axis labels

Each figure is emitted as a self-contained reproducible package:
  figN_<slug>.pdf / .png / .py / .receipt.json
Rules (repo house law): every plotted number is COMPUTED from a machine-readable
source and GATE-asserted against the P0 canonical register; a mismatch or an empty
set FAILS the build. The receipt prints MEASURED values, not template prose.

Run:  python build_figures.py   (exit 0 = all gates PASS and all figures built)
"""
import json, sys, hashlib, subprocess, platform, collections, re, shutil, os
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

REPO = Path(os.environ.get("TOE_REPO_ROOT",
        r"C:\Users\qiaoh\WorkBuddy\Claw\repos\_tmp_toe"))
REGISTRY   = REPO / "framework" / "axiom_registry.json"
P0         = REPO / "framework" / "p0_reconciliation_report.md"
PROOF_JSON = REPO / "framework" / "proof_rate.json"
DASH       = REPO / "framework" / "proof_rate_dashboard.md"
OUT = Path(os.environ.get("TOE_FIG_OUT", str(Path(__file__).resolve().parent / "out")))
OUT.mkdir(parents=True, exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import rcParams
import matplotlib.font_manager as fm
import numpy as np

# ---- publication style layer (the "复刻" of the reference figures) ----
def pick_sans():
    have = {f.name for f in fm.fontManager.ttflist}
    for c in ["Arial", "Helvetica", "DejaVu Sans"]:
        if c in have:
            return c
    return "DejaVu Sans"

def apply_pub_style():
    rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [pick_sans(), "DejaVu Sans"],
        "font.size": 10,
        "axes.titlesize": 12, "axes.titleweight": "bold", "axes.labelsize": 10.5,
        "axes.linewidth": 1.2, "axes.edgecolor": "#222222",
        "axes.axisbelow": True,
        "xtick.labelsize": 9, "ytick.labelsize": 9,
        "xtick.direction": "out", "ytick.direction": "out",
        "xtick.major.size": 4, "ytick.major.size": 4,
        "xtick.minor.size": 2, "ytick.minor.size": 2,
        "legend.fontsize": 9, "legend.frameon": True,
        "legend.edgecolor": "#222222", "legend.fancybox": False,
        "savefig.dpi": 300, "figure.autolayout": False,
        "mathtext.fontset": "dejavusans",
    })

def finalize(ax, grid=True):
    """Close all four spines, outward ticks, light grid — the reference look."""
    for s in ax.spines.values():
        s.set_visible(True); s.set_color("#222222"); s.set_linewidth(1.2)
    ax.tick_params(which="both", direction="out")
    if grid:
        ax.grid(True, which="major", linestyle="-", color="#DDDDDD", linewidth=0.8)
        ax.set_axisbelow(True)

apply_pub_style()

# academic-rigor palette: deep, high-saturation, distinguishable
C_BLUE, C_GREEN, C_RED, C_AMBER, C_GREY = "#1f4e79", "#2e6b3f", "#b02a2a", "#c98a2b", "#5a5a5a"

def sha256(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def git_head():
    try:
        return subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"],
                                        text=True).strip()
    except Exception:
        return "unknown"
def env_stamp():
    return {"python": platform.python_version(), "matplotlib": matplotlib.__version__,
            "numpy": np.__version__, "font": pick_sans(), "platform": platform.platform()}

# =========================================================================
# DATA EXTRACTION
# =========================================================================
def load_registry():
    reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    ax = reg["axioms"]
    by_cat = collections.Counter(a["category"] for a in ax)
    methods = collections.Counter(a.get("reduction_method") for a in ax if a.get("reducible"))
    return reg, ax, by_cat, methods

def parse_p0_tables():
    txt = P0.read_text(encoding="utf-8", errors="replace")
    five = {}
    for m in re.finditer(r"\|\s*sweep(\d)[^|]*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", txt):
        five[int(m.group(1))] = [int(m.group(i)) for i in range(2, 9)]
    evo = []
    for m in re.finditer(r"\|\s*(v7\.\d+|工作区[^|]*)[^|]*\|\s*\**(\d{3})\**\s*\|", txt):
        evo.append((m.group(1).strip(), int(m.group(2))))
    return five, evo

def load_proof():
    pr = json.loads(PROOF_JSON.read_text(encoding="utf-8"))
    cats = pr["categories"]
    dtxt = DASH.read_text(encoding="utf-8", errors="replace")
    def grab(pat):
        m = re.search(pat, dtxt); return int(m.group(1).replace(",", "")) if m else None
    total_hc = grab(r"人工策划定理总数\s*\|\s*([\d,]+)")
    zero_ax  = grab(r"零公理零\s*postulate\s*独立推导\**\s*\|\s*\**([\d,]+)")
    rate = re.search(r"真实证明率\**\s*\|\s*\**([\d.]+)%", dtxt)
    return pr, cats, {"handcrafted_total": total_hc, "zero_axiom_zero_sorry": zero_ax,
                      "honest_rate_pct": float(rate.group(1)) if rate else None}

# =========================================================================
# GATES
# =========================================================================
def run_gates(by_cat, methods, five, evo, honest):
    checks = []
    total = sum(by_cat.values())
    checks.append(("registry total == 448", total == 448, total))
    checks.append(("by_cat == 250/142/42/14",
                   [by_cat.get(k) for k in ("primitive","definitional","placeholder","schema")]
                   == [250,142,42,14], dict(by_cat)))
    checks.append(("reducible methods non-empty", len(methods) > 0, dict(methods)))
    checks.append(("five-class sweeps == 6 rows", len(five) == 6, sorted(five)))
    checks.append(("sweep1-6 total == 196", sum(v[0] for v in five.values()) == 196,
                   sum(v[0] for v in five.values())))
    cols = [sum(five[k][i] for k in five) for i in range(1,7)]
    checks.append(("five cols == 50/90/17/24/13 +2",
                   cols[:5]==[50,90,17,24,13] and cols[5]==2, cols))
    checks.append(("evolution chain has 445 & 253",
                   any(c==445 for _,c in evo) and any(c==253 for _,c in evo), evo))
    checks.append(("honest rate == 3.91%", honest["honest_rate_pct"] == 3.91, honest))
    checks.append(("22,328 / 571,611 present",
                   honest["zero_axiom_zero_sorry"]==22328 and honest["handcrafted_total"]==571611, honest))
    no_proof = cols[0]+cols[1]
    checks.append(("no-proof content == 140/196 = 71.4%",
                   no_proof==140 and round(no_proof/sum(cols)*100,1)==71.4,
                   {"no_proof":no_proof,"denom":sum(cols),"pct":round(no_proof/sum(cols)*100,1)}))
    checks.append(("substantive == 13/196 = 6.6%",
                   cols[4]==13 and round(cols[4]/sum(cols)*100,1)==6.6,
                   {"substantive":cols[4],"pct":round(cols[4]/sum(cols)*100,1)}))
    for name, ok, val in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}  -> measured: {val}")
    return checks, [n for n,ok,_ in checks if not ok]

# =========================================================================
# FIGURES (publication-grade)
# =========================================================================
def fig_registry(by_cat, methods):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10.4, 4.2),
                                 gridspec_kw={"width_ratios":[1,1.05]})
    order = ["primitive","definitional","placeholder","schema"]
    vals = [by_cat[k] for k in order]
    cols = [C_BLUE, C_GREEN, C_AMBER, C_RED]
    a1.bar(range(4), vals, color=cols, width=0.62, edgecolor="#222", linewidth=1.0)
    for i,v in enumerate(vals):
        a1.text(i, v+5, str(v), ha="center", fontsize=11, fontweight="bold")
    a1.set_xticks(range(4)); a1.set_xticklabels(order)
    a1.set_ylabel("axiom count"); a1.set_ylim(0, max(vals)*1.20)
    a1.set_title("(a) Registry taxonomy  (n = 448)")
    finalize(a1)
    # horizontal bar for methods (more rigorous than a donut)
    items = sorted(methods.items(), key=lambda kv: kv[1])
    names = [k for k,_ in items]; sizes = [v for _,v in items]
    cmap = plt.get_cmap("viridis")
    a2.barh(range(len(names)), sizes, color=[cmap(i/max(1,len(names)-1)) for i in range(len(names))],
            edgecolor="#222", linewidth=0.8)
    for i,s in enumerate(sizes):
        a2.text(s+1.2, i, str(s), va="center", fontsize=9.5, fontweight="bold")
    a2.set_yticks(range(len(names))); a2.set_yticklabels(names, fontsize=9)
    a2.set_xlabel("count"); a2.set_xlim(0, max(sizes)*1.20)
    a2.set_title(f"(b) Reduction method  (n = {sum(sizes)})")
    finalize(a2)
    fig.tight_layout(pad=1.6)
    return fig, {"by_category": dict(by_cat), "reducible_by_method": dict(methods)}

def fig_trajectory(evo):
    evo_sorted = sorted(evo, key=lambda x: x[1], reverse=True)
    def al(v): return "worktree" if not v.startswith("v7.") else v
    labels = [al(v) for v,_ in evo_sorted]; vals = [c for _,c in evo_sorted]
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    x = np.arange(len(vals))
    ax.plot(x, vals, marker="o", color=C_BLUE, lw=2.4, ms=9,
            markerfacecolor=C_BLUE, markeredgecolor="#222", markeredgewidth=1.0,
            zorder=3, label="live `axiom` declarations")
    for xi, v in zip(x, vals):
        ax.annotate(str(v), (xi, v), textcoords="offset points", xytext=(0,10),
                    ha="center", fontsize=10.5, fontweight="bold")
    for xi in range(1, len(vals)):
        d = vals[xi]-vals[xi-1]
        ax.annotate(f"{d}", (xi-0.5, (vals[xi]+vals[xi-1])/2),
                    textcoords="offset points", xytext=(0,9), ha="center",
                    fontsize=9, color=C_RED, fontweight="bold")
    ax.axhline(253, color=C_RED, ls="--", lw=1.4, zorder=2)
    ax.text(0.02, 253, " residual 253", transform=ax.get_yaxis_transform(),
            va="bottom", fontsize=8.5, color=C_RED)
    ax.set_xticks(x); ax.set_xticklabels(labels)
    ax.set_xlabel("governed release"); ax.set_ylabel(r"live \texttt{axiom} declarations")
    ax.set_ylim(min(vals)*0.82, max(vals)*1.10)
    ax.set_title("Axiom-count evolution chain: 445 \u2192 253")
    ax.legend(loc="upper right", framealpha=1.0)
    finalize(ax)
    fig.tight_layout()
    return fig, {"chain": evo_sorted}

def fig_taxonomy(five):
    classes = ["(1) vacuous\nplaceholder","(2) P\u2192P\nconditional","(3) data-def",
               "(4) redefn\nrfl","(5) substantive\nproof","(6) bundling"]
    cols = [sum(five[k][i] for k in sorted(five)) for i in range(1,7)]
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.6, 4.2),
                                 gridspec_kw={"width_ratios":[1.35,1]})
    colors = [C_RED, "#c96a2b", C_AMBER, "#7a9a4a", C_BLUE, C_GREY]
    a1.bar(range(6), cols, color=colors, width=0.66, edgecolor="#222", linewidth=1.0)
    for i,v in enumerate(cols):
        a1.text(i, v+1.5, f"{v}\n{v/sum(cols)*100:.1f}%", ha="center", fontsize=9)
    a1.set_xticks(range(6)); a1.set_xticklabels(classes, fontsize=8)
    a1.set_ylabel("closed entries"); a1.set_ylim(0, max(cols)*1.30)
    a1.set_title("(a) 196 closures by semantic class")
    finalize(a1)
    no_proof = cols[0]+cols[1]; denom = sum(cols)
    # three honest-content wedges only; the 2 bundling entries are shown in (a)
    # and noted in the caption, kept out of the ring to avoid label collision
    a2.pie([no_proof, cols[2]+cols[3], cols[4]],
           labels=[f"no proof content\n{no_proof} ({no_proof/denom*100:.1f}%)",
                   f"structural\n{cols[2]+cols[3]} ({(cols[2]+cols[3])/denom*100:.1f}%)",
                   f"substantive\n{cols[4]} ({cols[4]/denom*100:.1f}%)"],
           colors=[C_RED, C_AMBER, C_BLUE], startangle=120,
           counterclock=False, radius=1.15,
           wedgeprops={"width":0.42,"edgecolor":"#222","linewidth":1.0},
           textprops={"fontsize":8.5})
    a2.set_title(f"(b) Honest split  (denom = {denom})")
    a2.set_xlim(-1.9, 1.9); a2.set_ylim(-1.7, 1.7)
    fig.tight_layout(pad=1.6)
    return fig, {"per_class": dict(zip([c.split(chr(10))[0] for c in classes], cols)),
                 "no_proof_content": no_proof, "canonical_denominator": denom,
                 "no_proof_pct": round(no_proof/denom*100,1)}

def fig_proof_rate(cats, honest):
    fig, ax = plt.subplots(figsize=(8.6, 4.2))
    names = ["honest\nzero-axiom & zero-sorry\n/ 571,611 handcrafted",
             "dashboard\n(theorem-count)\nSTALE", "batch tier\n(machine-\ngenerated)", "other"]
    vals = [honest["honest_rate_pct"], cats["handcrafted"]["true_proof_rate_pct"],
            cats["batch"]["true_proof_rate_pct"], cats["other"]["true_proof_rate_pct"]]
    colors = [C_RED, C_AMBER, C_GREEN, C_GREY]
    ax.bar(range(4), vals, color=colors, width=0.6, edgecolor="#222", linewidth=1.0)
    for i,v in enumerate(vals):
        ax.text(i, v+2.2, f"{v}%", ha="center", fontsize=11, fontweight="bold")
    ax.axhline(3.91, color=C_RED, ls="--", lw=1.4)
    ax.text(3.45, 3.91, "honest 3.91%", transform=ax.get_yaxis_transform(),
            va="top", ha="right", fontsize=8.5, color=C_RED)
    ax.set_xticks(range(4)); ax.set_xticklabels(names, fontsize=8)
    ax.set_ylabel("reported proof rate (%)"); ax.set_ylim(0, 120)
    ax.set_title("One corpus, four calibers \u2014 a metric is a (number, caliber) pair")
    finalize(ax)
    fig.tight_layout()
    return fig, {"honest_pct": honest["honest_rate_pct"],
                 "handcrafted_dashboard_pct": cats["handcrafted"]["true_proof_rate_pct"],
                 "batch_pct": cats["batch"]["true_proof_rate_pct"],
                 "other_pct": cats["other"]["true_proof_rate_pct"], "raw": honest}

# =========================================================================
# BUILD
# =========================================================================
def emit(name, fig, data, extra):
    pdf = OUT / f"{name}.pdf"; png = OUT / f"{name}.png"
    fig.savefig(pdf, format="pdf", bbox_inches="tight")
    fig.savefig(png, format="png", dpi=300, bbox_inches="tight")
    plt.close(fig); shutil.copy(__file__, OUT / f"{name}.py")
    receipt = {"figure": name,
        "generated_at_utc": __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat(),
        "style_profile": "classic_academic_rigor (closed spines, outward ticks, light grid, bold titles, sans-serif, dashed reference lines)",
        "sources": {"axiom_registry.json": sha256(REGISTRY), "p0_reconciliation_report.md": sha256(P0),
                    "proof_rate.json": sha256(PROOF_JSON), "proof_rate_dashboard.md": sha256(DASH)},
        "git_head": git_head(), "environment": env_stamp(), "measured": data,
        "artifacts": {"pdf": pdf.name, "png": png.name, "pdf_sha256": sha256(pdf), "png_sha256": sha256(png)},
        "assertions": extra}
    (OUT / f"{name}.receipt.json").write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    return receipt

def main():
    reg, ax, by_cat, methods = load_registry()
    five, evo = parse_p0_tables()
    pr, cats, honest = load_proof()
    print("== GATES ==")
    checks, failed = run_gates(by_cat, methods, five, evo, honest)
    if failed:
        print(f"\n!! {len(failed)} gate(s) FAILED: {failed}\nbuild aborted — figures must not lie.")
        return 2
    print("\n== BUILD ==")
    extra = {"gates": [{"check": n, "pass": ok, "measured": str(v)} for n, ok, v in checks]}
    for name, fn in [("fig1_registry_anatomy", lambda: fig_registry(by_cat, methods)),
                     ("fig2_reduction_trajectory", lambda: fig_trajectory(evo)),
                     ("fig3_five_class_taxonomy", lambda: fig_taxonomy(five)),
                     ("fig4_proof_rate_calibers", lambda: fig_proof_rate(cats, honest))]:
        fig, data = fn(); r = emit(name, fig, data, extra)
        print(f"  built {name}: pdf={r['artifacts']['pdf_sha256'][:12]} png={r['artifacts']['png_sha256'][:12]}")
    (OUT / "index.json").write_text(json.dumps({
        "figures": ["fig1_registry_anatomy","fig2_reduction_trajectory","fig3_five_class_taxonomy","fig4_proof_rate_calibers"],
        "style_profile": "classic_academic_rigor", "git_head": git_head(),
        "environment": env_stamp(), "all_gates_pass": True}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nALL GATES PASS - 4 publication-grade figure packages written to", OUT)
    return 0

if __name__ == "__main__":
    sys.exit(main())
