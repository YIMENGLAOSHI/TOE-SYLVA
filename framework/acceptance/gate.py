#!/usr/bin/env python3
"""Acceptance gate: merge status.json (proof colour) with FA-001 records (acceptance colour).

    python acceptance/gate.py --status <status.json> --records <dir|file> --anchors <trust_anchors.json>

Exit codes: 0 all accepted, 1 any provisional, 2 any unaccepted/revoked, 3 usage error.
"""
import argparse
import glob
import json
import os
import sys

REQUIRED = ["protocol", "theorem", "statement_hash", "artifact_commit",
            "proof_status_ref", "checker", "soundness_evidence",
            "fidelity", "risk_class", "trust_anchor", "revocation", "status"]


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def anchor_index(path):
    if not path or not os.path.exists(path):
        return {}
    data = load_json(path)
    return {a["id"]: a for a in data.get("anchors", [])}


def eval_record(rec, anchors_idx):
    blockers, notes = [], []

    missing = [k for k in REQUIRED if k not in rec]
    if missing:
        return "unaccepted", ["missing: " + ", ".join(missing)], notes

    if rec.get("protocol") != "FA-001":
        blockers.append("protocol != FA-001")

    psr = rec.get("proof_status_ref") or {}
    if psr.get("tainted") is True:
        blockers.append("tainted: true")
    elif psr.get("health_class") not in (None, "clean"):
        notes.append("health_class=%s" % psr.get("health_class"))

    ta = rec.get("trust_anchor") or {}
    if not ta.get("assumption") or not ta.get("public_ref"):
        blockers.append("trust_anchor incomplete")
    anchor_id = ta.get("id")
    if anchor_id:
        if anchor_id not in anchors_idx:
            blockers.append("trust_anchor.id %s not registered" % anchor_id)
        elif anchors_idx[anchor_id].get("public_ref") != ta.get("public_ref"):
            blockers.append("trust_anchor.public_ref differs from registry")

    if rec.get("risk_class") == "high":
        ic = rec.get("independent_checker") or {}
        if not ic.get("impl") or not ic.get("shared_spec_source"):
            blockers.append("risk=high needs independent_checker.impl + shared_spec_source")

    fid = rec.get("fidelity") or {}
    if not fid.get("reviewer"):
        blockers.append("fidelity.reviewer missing")
    sentiment = fid.get("statement_matches_intent")
    if sentiment == "weaker_than_intent":
        notes.append("statement weaker than intent")
    elif sentiment == "unknown":
        notes.append("statement fidelity unknown")

    rev = rec.get("revocation") or {}
    if not rev.get("trigger") or not rev.get("process"):
        blockers.append("revocation incomplete")

    if rec.get("status") == "revoked":
        return "revoked", [], notes
    if blockers:
        return "unaccepted", blockers, notes
    if notes:
        return "provisional", [], notes
    return "accepted", [], notes


def collect(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out.extend(sorted(glob.glob(os.path.join(p, "**", "*.json"), recursive=True)))
        else:
            out.append(p)
    return [p for p in out if not p.endswith("trust_anchors.json")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--status", default=None, help="status.json from status_deriver")
    ap.add_argument("--records", nargs="+", required=True)
    ap.add_argument("--anchors", default=None)
    args = ap.parse_args()

    anchors_idx = anchor_index(args.anchors)

    global_status = None
    if args.status and os.path.exists(args.status):
        sj = load_json(args.status)
        totals = sj.get("totals", {})
        global_status = {
            "sorry_code": totals.get("sorry_code"),
            "axiom_raw": totals.get("axiom_raw"),
        }

    records = collect(args.records)
    if not records:
        sys.stderr.write("no acceptance records found\n")
        return 3

    worst, counts = 0, {}
    for rp in records:
        try:
            rec = load_json(rp)
        except Exception as e:  # noqa: BLE001
            print("ERROR %s: %s" % (rp, e))
            worst = 2
            continue
        status, blockers, notes = eval_record(rec, anchors_idx)
        counts[status] = counts.get(status, 0) + 1
        worst = max(worst, {"accepted": 0, "provisional": 1}.get(status, 2))
        print("%-9s %s" % (status.upper(), rec.get("theorem", rp)))
        for b in blockers:
            print("          blocker: " + b)
        for n in notes:
            print("          note: " + n)

    if global_status:
        print("\nproof colour (from status.json): sorry_code=%s axiom_raw=%s"
              % (global_status["sorry_code"], global_status["axiom_raw"]))
        if global_status.get("sorry_code"):
            print("WARNING repo-wide sorry_code>0; any accepted record must justify local absence")

    print("\nsummary: " + ", ".join("%s=%d" % (k, v) for k, v in sorted(counts.items())))
    return worst


if __name__ == "__main__":
    sys.exit(main())
