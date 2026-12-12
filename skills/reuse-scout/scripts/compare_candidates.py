"""Compare local reuse candidates against must-have requirements."""
import argparse
import json
import sys
from pathlib import Path


def compare(data, *, evidence_queue=False):
    required = data["required"]
    if not isinstance(required, list) or not required or any(
        not isinstance(k, str) or not k.strip() for k in required
    ) or len(set(required)) != len(required):
        raise ValueError("required must contain unique, nonempty requirement names")
    candidates = data["candidates"]
    if not isinstance(candidates, list):
        raise ValueError("candidates must be a list")
    results = []
    known = set(required)
    if evidence_queue:
        # Group checks by the evidence needed, excluding known failures.
        pending = {key: [] for key in required}
    seen = set()
    for candidate in candidates:
        name, checks = candidate["name"], candidate["checks"]
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("candidate names must be nonempty and unique")
        seen.add(name)
        if not isinstance(checks, dict) or not known.issuperset(checks):
            raise ValueError(f"{name}: checks must use declared requirement names")
        failed, missing, evidence = [], [], {}
        for requirement in required:
            if requirement not in checks:
                missing.append(requirement)
                continue
            check = checks[requirement]
            outcome, source = check["result"], check["source"]
            if outcome not in ("pass", "fail") or not isinstance(source, str) or not source.strip():
                raise ValueError(f"{name}/{requirement}: supply pass or fail and a source")
            if not evidence_queue:
                evidence[requirement] = source
            if outcome == "fail":
                failed.append(requirement)
        status = "excluded" if failed else "needs_evidence" if missing else "meets_requirements"
        if evidence_queue:
            if not failed:
                for key in missing:
                    pending[key].append(name)
        else:
            results.append(dict(name=name, status=status, failed=failed, missing=missing, sources=evidence))
    if evidence_queue:
        return {key: names for key, names in pending.items() if names}
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matrix", type=Path)
    parser.add_argument("--evidence-queue", action="store_true",
                        help="Group missing checks by requirement for candidates without a failed check")
    args = parser.parse_args()
    try:
        report = compare(json.loads(args.matrix.read_text(encoding="utf-8-sig")), evidence_queue=args.evidence_queue)
    except (ValueError, UnicodeError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f"Invalid candidate matrix: {exc}\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
