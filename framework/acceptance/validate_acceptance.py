#!/usr/bin/env python3
"""FA-001 acceptance validator.

Reads acceptance records (JSON) and decides one of four statuses:
accepted / provisional / unaccepted / revoked.

v2 adds four checks that the Lean community incident made unavoidable: a body announced
"comparator and kernel passed" without publishing tool versions or full output logs, and
bundled checkers that exited with code 2 were read as rejection when they only meant
"this checker cannot handle that type". Both failure modes are checkable.

  1. checker.version must be exact      - "4.x" cannot be reproduced a year later
  2. every non-zero exit code needs a note - non-zero is not failure; unexplained non-zero is
  3. coverage.scope and out_of_scope required - "proved" is meaningless without its boundary
  4. bit-identical build claims need two matching hashes

Usage:
    python validate_acceptance.py <file-or-dir> [...]
Exit codes:
    0 all accepted; 1 at least one provisional; 2 any unaccepted or revoked; 3 usage error
"""
import json
import os
import re
import sys

REQUIRED = ["protocol", "theorem", "statement_hash", "artifact_commit",
            "proof_status_ref", "checker", "soundness_evidence",
            "fidelity", "risk_class", "trust_anchor", "revocation", "status",
            "coverage"]

ALLOWED_STATUS = {"accepted", "provisional", "unaccepted", "revoked"}
VAGUE_VERSION = re.compile(r"(^|[.\-])[xX*]$|latest|current|\bTBD\b")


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

    chk = rec.get("checker") or {}
    version = str(chk.get("version") or "")
    if not version:
        blockers.append("checker.version missing")
    elif VAGUE_VERSION.search(version):
        blockers.append("checker.version '%s' is not exact: a wildcard version cannot be "
                        "re-checked later; record the concrete toolchain string" % version)

    codes = chk.get("exit_codes")
    if codes is None:
        blockers.append("checker.exit_codes missing: state them explicitly, including the "
                        "empty case, so 'no non-zero exit' is a fact rather than an omission")
    elif not isinstance(codes, list):
        blockers.append("checker.exit_codes must be a list of {code, meaning}")
    else:
        for e in codes:
            if not isinstance(e, dict) or "code" not in e:
                blockers.append("checker.exit_codes entry without code")
                continue
            if e.get("code") != 0 and not e.get("meaning"):
                blockers.append("exit code %s recorded without meaning: a non-zero code only "
                                "means the checker could not decide, not that the proof failed"
                                % e.get("code"))

    cov = rec.get("coverage") or {}
    if not cov.get("scope"):
        blockers.append("coverage.scope missing: which statements does this acceptance cover")
    if not cov.get("out_of_scope"):
        blockers.append("coverage.out_of_scope missing: what remains outside the proof; "
                        "an unbounded 'proved' is the most common overclaim")

    build = rec.get("build") or {}
    if build.get("claimed_bit_identical") is True:
        hashes = build.get("build_hashes") or []
        if len(hashes) < 2:
            blockers.append("claimed_bit_identical requires at least two build hashes")
        elif len(set(hashes)) != 1:
            blockers.append("claimed_bit_identical but build hashes differ: %s" % hashes)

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
            print("         reason:  " + d)

    print("\nsummary: " + ", ".join("%s=%d" % (k, v) for k, v in sorted(counts.items())))
    return worst


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
