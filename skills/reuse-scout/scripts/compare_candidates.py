"""Compare local reuse candidates against must-have requirements."""
import argparse
import json
import sys
from pathlib import Path


def compare(data):
    required = data["required"]
    if not isinstance(required, list) or not required or any(
        not isinstance(k, str) or not k.strip() for k in required
    ) or len(set(required)) != len(required):
        raise ValueError("required must contain unique, nonempty requirement names")
    candidates = data["candidates"]
    if not isinstance(candidates, list):
        raise ValueError("candidates must be a list")
    results = []
    seen = set()
    for candidate in candidates:
        name, checks = candidate["name"], candidate["checks"]
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("candidate names must be nonempty and unique")
        seen.add(name)
        if not isinstance(checks, dict) or set(checks) - set(required):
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
            evidence[requirement] = source
            if outcome == "fail":
                failed.append(requirement)
        status = "excluded" if failed else "needs_evidence" if missing else "meets_requirements"
        results.append(dict(name=name, status=status, failed=failed, missing=missing, sources=evidence))
    return results


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("matrix", type=Path)
    args = parser.parse_args()
    try:
        report = compare(json.loads(args.matrix.read_text(encoding="utf-8-sig")))
    except (ValueError, UnicodeError, KeyError, TypeError, OSError) as exc:
        parser.exit(2, f"Invalid candidate matrix: {exc}\n")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
