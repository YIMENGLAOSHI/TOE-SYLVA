#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TOE-SYLVA main-paper figure pipeline (ClawsGO-style reproducible packages).

Each figure is emitted as a self-contained reproducible package:
  figN_<slug>.pdf          vector, for \\includegraphics in LaTeX
  figN_<slug>.png          300 dpi preview
  figN_<slug>.py           this generator (copied per-figure for archival)
  figN_<slug>.receipt.json source hashes + MEASURED values + env + git HEAD + assertions

Design rules (repo house law):
  * Every plotted number is COMPUTED from a machine-readable source, never typed.
  * GATE assertions compare computed vs the paper's canonical register; a mismatch
    or an empty set FAILS the build (no silent green).
  * The receipt prints measured values, not template prose.

Run:  python build_figures.py
Exit: 0 = all figures built and all gates PASS; non-zero = a gate failed.
"""
import json, sys, hashlib, subprocess, platform, collections, re, shutil, os
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")

# ---- locate repo (env overrides make the same script run in containers) ----
REPO = Path(os.environ.get("TOE_REPO_ROOT",
        r"C:\Users\qiaoh\WorkBuddy\Claw\repos\_tmp_toe"))
REGISTRY = REPO / "framework" / "axiom_registry.json"
P0 = REPO / "framework" / "p0_reconciliation_report.md"
PROOF_JSON = REPO / "framework" / "proof_rate.json"
DASH = REPO / "framework" / "proof_rate_dashboard.md"
OUT = Path(os.environ.get("TOE_FIG_OUT", str(Path(__file__).resolve().parent / "out")))
OUT.mkdir(parents=True, exist_ok=True)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

def sha256(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def git_head():
    try:
        return subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"],
                                        text=True).strip()
    except Exception:
        return "unknown"

def env_stamp():
    return {"python": platform.python_version(),
            "matplotlib": matplotlib.__version__,
            "numpy": np.__version__, "platform": platform.platform()}

# =========================================================================
# DATA EXTRACTION (single source of truth per panel)
# =========================================================================
def load_registry():
    reg = json.loads(REGISTRY.read_text(encoding="utf-8"))
    ax = reg["axioms"]
    by_cat = collections.Counter(a["category"] for a in ax)
    methods = collections.Counter(a.get("reduction_method") for a in ax if a.get("reducible"))
    return reg, ax, by_cat, methods

def parse_p0_tables():
    txt = P0.read_text(encoding="utf-8", errors="replace")
    # §4 five-class: rows sweep1..6 -> [total, c1..c5, bundle]
    five = {}
    for m in re.finditer(r"\|\s*sweep(\d)[^|]*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", txt):
        five[int(m.group(1))] = [int(m.group(i)) for i in range(2, 9)]
    # §5 evolution chain: version -> decl count
    evo = []
    for m in re.finditer(r"\|\s*(v7\.\d+|工作区[^|]*)[^|]*\|\s*\**(\d{3})\**\s*\|", txt):
        evo.append((m.group(1).strip(), int(m.group(2))))
    return five, evo

def load_proof():
    pr = json.loads(PROOF_JSON.read_text(encoding="utf-8"))
    cats = pr["categories"]
    # canonical 3.91% from dashboard
    dtxt = DASH.read_text(encoding="utf-8", errors="replace")
    def grab(pat):
        m = re.search(pat, dtxt)
        return int(m.group(1).replace(",", "")) if m else None
    total_hc = grab(r"人工策划定理总数\s*\|\s*([\d,]+)")
    zero_ax  = grab(r"零公理零\s*postulate\s*独立推导\**\s*\|\s*\**([\d,]+)")
    rate     = re.search(r"真实证明率\**\s*\|\s*\**([\d.]+)%", dtxt)
    rate = float(rate.group(1)) if rate else None
    return pr, cats, {"handcrafted_total": total_hc, "zero_axiom_zero_sorry": zero_ax,
                      "honest_rate_pct": rate}

# =========================================================================
# GATES  (fail loudly; assert non-empty; print MEASURED values)
# =========================================================================
class GateError(Exception): pass
def gate(cond, msg):
    if not cond: raise GateError(msg)

def run_gates(by_cat, methods, five, evo, honest):
    checks = []
    total = sum(by_cat.values())
    checks.append(("registry total == 448", total == 448, total))
    checks.append(("by_cat == 250/142/42/14",
                   [by_cat.get(k) for k in ("primitive","definitional","placeholder","schema")]
                   == [250,142,42,14], dict(by_cat)))
    checks.append(("reducible methods non-empty", len(methods) > 0, dict(methods)))
    checks.append(("five-class sweeps == 6 rows", len(five) == 6, sorted(five)))
    s16 = sum(v[0] for v in five.values())
    checks.append(("sweep1-6 total == 196", s16 == 196, s16))
    # column sums
    cols = [sum(five[k][i] for k in five) for i in range(1,7)]
    checks.append(("five cols == 50/90/17/24/13 +2",
                   cols[:5] == [50,90,17,24,13] and cols[5] == 2, cols))
    checks.append(("evolution chain has 445 & 253",
                   any(c==445 for _,c in evo) and any(c==253 for _,c in evo), evo))
    checks.append(("honest rate == 3.91%", honest["honest_rate_pct"] == 3.91, honest))
    checks.append(("22,328 / 571,611 present",
                   honest["zero_axiom_zero_sorry"]==22328 and honest["handcrafted_total"]==571611,
                   honest))
    # canonical paper calibers (140/196 = 71.4%, 13/196 = 6.6%)
    no_proof = cols[0]+cols[1]
    checks.append(("no-proof content == 140/196 = 71.4%",
                   no_proof == 140 and round(no_proof/sum(cols)*100,1) == 71.4,
                   {"no_proof": no_proof, "denom": sum(cols),
                    "pct": round(no_proof/sum(cols)*100,1)}))
    checks.append(("substantive == 13/196 = 6.6%",
                   cols[4] == 13 and round(cols[4]/sum(cols)*100,1) == 6.6,
                   {"substantive": cols[4], "pct": round(cols[4]/sum(cols)*100,1)}))
    for name, ok, val in checks:
        print(f"  [{'PASS' if ok else 'FAIL'}] {name}  -> measured: {val}")
    failed = [n for n,ok,_ in checks if not ok]
    return checks, failed

# =========================================================================
# FIGURES
# =========================================================================
PALETTE = {"primitive":"#2c5f7c","definitional":"#4a90a4","placeholder":"#e0a458","schema":"#c1554d"}

def fig_registry(by_cat, methods):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.0, 3.6))
    order = ["primitive","definitional","placeholder","schema"]
    vals = [by_cat[k] for k in order]
    a1.bar(range(4), vals, color=[PALETTE[k] for k in order], width=0.62)
    for i,v in enumerate(vals):
        a1.text(i, v+4, str(v), ha="center", fontsize=9, fontweight="bold")
    a1.set_xticks(range(4)); a1.set_xticklabels(order, fontsize=8)
    a1.set_ylabel("axiom count"); a1.set_title("Registry taxonomy (n=448)", fontsize=10)
    a1.set_ylim(0, max(vals)*1.18); a1.grid(axis="y", alpha=0.25)
    labels = list(methods.keys()); sizes = list(methods.values())
    a2.pie(sizes, labels=[f"{l}\n{s}" for l,s in zip(labels,sizes)],
           colors=plt.cm.Set2(np.linspace(0,1,len(labels))), startangle=90,
           textprops={"fontsize":7.5}, wedgeprops={"width":0.55})
    a2.set_title(f"Reduction method (reducible, n={sum(sizes)})", fontsize=10)
    fig.suptitle("", y=0.99)
    fig.tight_layout()
    return fig, {"by_category": dict(by_cat), "reducible_by_method": dict(methods)}

def fig_trajectory(evo):
    evo_sorted = sorted(evo, key=lambda x: x[1], reverse=True)
    def ascii_label(v):
        return "worktree" if not v.startswith("v7.") else v
    labels = [ascii_label(v) for v,_ in evo_sorted]; vals = [c for _,c in evo_sorted]
    fig, ax = plt.subplots(figsize=(8.4, 3.8))
    x = np.arange(len(vals))
    ax.plot(x, vals, marker="o", color="#2c5f7c", lw=2, ms=7)
    for xi, v in zip(x, vals):
        ax.annotate(str(v), (xi, v), textcoords="offset points", xytext=(0,8),
                    ha="center", fontsize=9, fontweight="bold")
    for xi in range(1, len(vals)):
        d = vals[xi]-vals[xi-1]
        ax.annotate(f"{d}", (xi-0.5, (vals[xi]+vals[xi-1])/2), ha="center",
                    fontsize=8, color="#c1554d")
    ax.set_xticks(x); ax.set_xticklabels(labels, fontsize=8, rotation=15)
    ax.set_ylabel("live `^axiom` declarations")
    ax.set_title("Axiom-count evolution chain (445 → 253)", fontsize=11)
    ax.set_ylim(min(vals)*0.85, max(vals)*1.08); ax.grid(alpha=0.25)
    fig.tight_layout()
    return fig, {"chain": evo_sorted}

def fig_taxonomy(five):
    classes = ["① vacuous\nplaceholder","② P→P\nconditional","③ data-def",
               "④ redefinition\nrfl","⑤ substantive\nproof","⑥ bundling*"]
    cols = [sum(five[k][i] for k in sorted(five)) for i in range(1,7)]
    content = cols[:5]; total_content = sum(content)
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(9.2, 3.9),
                                 gridspec_kw={"width_ratios":[1.35,1]})
    colors = ["#c1554d","#e08a4a","#e0c05a","#7aa874","#2c5f7c","#999999"]
    bars = a1.bar(range(6), cols, color=colors, width=0.66)
    for i,v in enumerate(cols):
        pct = v/sum(cols)*100
        a1.text(i, v+1.2, f"{v}\n{pct:.1f}%", ha="center", fontsize=8)
    a1.set_xticks(range(6)); a1.set_xticklabels(classes, fontsize=7)
    a1.set_ylabel("closed entries"); a1.set_ylim(0, max(cols)*1.28)
    a1.set_title("196 closures by semantic class", fontsize=10)
    a1.grid(axis="y", alpha=0.22)
    # CANONICAL denominator = 196 (paper caliber: 140/196 = 71.4%, 13/196 = 6.6%)
    no_proof = cols[0]+cols[1]
    canon_total = sum(cols)  # 196 incl. bundling
    a2.pie([no_proof, cols[2]+cols[3], cols[4], cols[5]],
           labels=[f"no proof content\n{no_proof} ({no_proof/canon_total*100:.1f}%)",
                   f"structural\n{cols[2]+cols[3]} ({(cols[2]+cols[3])/canon_total*100:.1f}%)",
                   f"substantive\n{cols[4]} ({cols[4]/canon_total*100:.1f}%)",
                   f"bundling\n{cols[5]}"],
           colors=["#c1554d","#e0c05a","#2c5f7c","#999999"], startangle=90,
           textprops={"fontsize":8}, wedgeprops={"width":0.55})
    a2.set_title("Honest content split (denominator 196)", fontsize=10)
    fig.tight_layout()
    return fig, {"per_class": dict(zip([c.split(chr(10))[0] for c in classes], cols)),
                 "no_proof_content": no_proof, "canonical_denominator": canon_total,
                 "no_proof_pct": round(no_proof/canon_total*100,1)}

def fig_proof_rate(cats, honest):
    fig, ax = plt.subplots(figsize=(8.4, 3.7))
    names = ["honest\n(zero-axiom & zero-sorry\n/ handcrafted 571,611)",
             "dashboard\n(theorems w/ 0 axiom 0 sorry\n/ handcrafted, STALE)",
             "batch tier\n(machine-generated)", "other"]
    vals = [honest["honest_rate_pct"], cats["handcrafted"]["true_proof_rate_pct"],
            cats["batch"]["true_proof_rate_pct"], cats["other"]["true_proof_rate_pct"]]
    cols = ["#c1554d","#e0a458","#7aa874","#8a8a8a"]
    b = ax.bar(range(4), vals, color=cols, width=0.6)
    for i,v in enumerate(vals):
        ax.text(i, v+1.5, f"{v}%", ha="center", fontsize=10, fontweight="bold")
    ax.set_xticks(range(4)); ax.set_xticklabels(names, fontsize=7.5)
    ax.set_ylabel("reported proof rate (%)"); ax.set_ylim(0, 118)
    ax.set_title("Same corpus, different calibers → metrics are (number, caliber) pairs",
                 fontsize=10)
    ax.grid(axis="y", alpha=0.22)
    fig.tight_layout()
    return fig, {"honest_pct": honest["honest_rate_pct"],
                 "handcrafted_dashboard_pct": cats["handcrafted"]["true_proof_rate_pct"],
                 "batch_pct": cats["batch"]["true_proof_rate_pct"],
                 "other_pct": cats["other"]["true_proof_rate_pct"],
                 "raw": honest}

# =========================================================================
# BUILD
# =========================================================================
def emit(name, fig, data, receipt_extra):
    pdf = OUT / f"{name}.pdf"; png = OUT / f"{name}.png"
    fig.savefig(pdf, format="pdf", bbox_inches="tight")
    fig.savefig(png, format="png", dpi=300, bbox_inches="tight")
    plt.close(fig)
    shutil.copy(__file__, OUT / f"{name}.py")
    receipt = {
        "figure": name,
        "generated_at_utc": __import__("datetime").datetime.utcnow().isoformat()+"Z",
        "sources": {
            "axiom_registry.json": sha256(REGISTRY),
            "p0_reconciliation_report.md": sha256(P0),
            "proof_rate.json": sha256(PROOF_JSON),
            "proof_rate_dashboard.md": sha256(DASH),
        },
        "git_head": git_head(),
        "environment": env_stamp(),
        "measured": data,
        "artifacts": {"pdf": pdf.name, "png": png.name,
                      "pdf_sha256": sha256(pdf), "png_sha256": sha256(png)},
        "assertions": receipt_extra,
    }
    (OUT / f"{name}.receipt.json").write_text(
        json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    return receipt

def main():
    reg, ax, by_cat, methods = load_registry()
    five, evo = parse_p0_tables()
    pr, cats, honest = load_proof()
    print("== GATES ==")
    checks, failed = run_gates(by_cat, methods, five, evo, honest)
    if failed:
        print(f"\n!! {len(failed)} gate(s) FAILED: {failed}")
        print("build aborted — figures must not lie.")
        return 2
    print("\n== BUILD ==")
    astate = [(n, ok, val) for n, ok, val in checks]
    extra = {"gates": [{"check": n, "pass": ok, "measured": str(v)} for n, ok, v in astate]}
    for name, fn in [("fig1_registry_anatomy", lambda: fig_registry(by_cat, methods)),
                     ("fig2_reduction_trajectory", lambda: fig_trajectory(evo)),
                     ("fig3_five_class_taxonomy", lambda: fig_taxonomy(five)),
                     ("fig4_proof_rate_calibers", lambda: fig_proof_rate(cats, honest))]:
        fig, data = fn()
        r = emit(name, fig, data, extra)
        print(f"  built {name}: pdf={r['artifacts']['pdf_sha256'][:12]} "
              f"png={r['artifacts']['png_sha256'][:12]}")
    (OUT / "index.json").write_text(json.dumps({
        "figures": ["fig1_registry_anatomy","fig2_reduction_trajectory",
                    "fig3_five_class_taxonomy","fig4_proof_rate_calibers"],
        "git_head": git_head(), "environment": env_stamp(),
        "all_gates_pass": True}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\nALL GATES PASS · 4 reproducible figure packages written to", OUT)
    return 0

if __name__ == "__main__":
    sys.exit(main())
