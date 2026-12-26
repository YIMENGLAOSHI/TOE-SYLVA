#!/usr/bin/env python3
"""FA-001 acceptance validator.

Reads acceptance records (JSON) and decides one of four statuses:
accepted / provisional / unaccepted / revoked.

Usage:
    python validate_acceptance.py <file-or-dir> [...]
Exit codes:
    0 all accepted; 1 at least one provisional; 2 any unaccepted or revoked; 3 usage error
"""
import json
import os
import sys

REQUIRED = ["protocol", "theorem", "statement_hash", "artifact_commit",
            "proof_status_ref", "checker", "soundness_evidence",
            "fidelity", "risk_class", "trust_anchor", "revocation", "status"]

ALLOWED_STATUS = {"accepted", "provisional", "unaccepted", "revoked"}


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f), path


def check(rec):
    """Return (status, blockers, downgrades)."""
    blockers, downgrades = [], []

    missing = [k for k in REQUIRED if k not in rec]
    if missing:
        blockers.append("missing fields: " + ", ".join(missing))
    if missing:
        return "unaccepted", blockers, downgrades

    if rec.get("protocol") != "FA-001":
        blockers.append("protocol must be FA-001")
    if not str(rec.get("statement_hash", "")).startswith("sha256:"):
        blockers.append("statement_hash must be sha256:<64 hex>")

    anchor = rec.get("trust_anchor") or {}
    if not anchor.get("assumption") or not anchor.get("public_ref"):
        blockers.append("trust_anchor incomplete: needs assumption + public_ref")

    psr = rec.get("proof_status_ref") or {}
    if psr.get("tainted") is True:
        blockers.append("proof_status_ref.tainted=true")
    if psr.get("health_class") not in (None, "clean"):
        downgrades.append("proof_status_ref.health_class=%s" % psr.get("health_class"))

    risk = rec.get("risk_class")
    indep = rec.get("independent_checker") or {}
    if risk == "high":
        if not indep.get("impl") or not indep.get("shared_spec_source"):
            blockers.append("risk_class=high requires independent_checker.impl + shared_spec_source")

    fid = rec.get("fidelity") or {}
    if not fid.get("reviewer"):
        blockers.append("fidelity.reviewer missing (human sign-off required)")
    if fid.get("statement_matches_intent") == "weaker_than_intent":
        downgrades.append("statement weaker than intent")
    if fid.get("statement_matches_intent") == "unknown":
        downgrades.append("statement fidelity unknown")

    sound = rec.get("soundness_evidence") or {}
    if not sound.get("detected"):
        downgrades.append("soundness evidence has no detection result")

    rev = rec.get("revocation") or {}
    if not rev.get("trigger") or not rev.get("process"):
        blockers.append("revocation incomplete: needs trigger + process")

    declared = rec.get("status")
    if declared not in ALLOWED_STATUS:
        blockers.append("status not in %s" % sorted(ALLOWED_STATUS))

    if blockers:
        return "unaccepted", blockers, downgrades
    if declared == "revoked":
        return "revoked", [], downgrades
    if downgrades:
        return "provisional", [], downgrades
    return "accepted", [], downgrades


def walk(targets):
    out = []
    for t in targets:
        if os.path.isdir(t):
            for dirpath, _, names in os.walk(t):
                for n in sorted(names):
                    if n.endswith(".json") and n != "acceptance.schema.json":
                        out.append(os.path.join(dirpath, n))
        else:
            out.append(t)
    return out


def main(argv):
    if not argv:
        sys.stderr.write(__doc__)
        return 3
    files = walk(argv)
    if not files:
        sys.stderr.write("no input files\n")
        return 3

    worst = 0
    counts = {}
    for f in files:
        try:
            rec, path = load(f)
        except Exception as e:  # noqa: BLE001
            print("ERROR %s: %s" % (f, e))
            worst = max(worst, 2)
            continue
        status, blockers, downgrades = check(rec)
        counts[status] = counts.get(status, 0) + 1
        if status in ("unaccepted", "revoked"):
            worst = max(worst, 2)
        elif status == "provisional":
            worst = max(worst, 1)
        mark = {"accepted": "PASS", "provisional": "WARN",
                "unaccepted": "FAIL", "revoked": "REVOKED"}[status]
        print("%-8s %-28s %s" % (mark, rec.get("theorem", path)[:28], status))
        for b in blockers:
            print("         blocker: " + b)
        for d in downgrades:
            print("         why-provisional: " + d)

    print("\nsummary: " + ", ".join("%s=%d" % (k, v) for k, v in sorted(counts.items())))
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
