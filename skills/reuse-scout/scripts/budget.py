"""Preview a batch of research operations against Reuse Scout's mode limits."""
import argparse
import json

LIMITS = {"quick": (3, 5, 2), "standard": (6, 12, 3), "deep": (12, 24, 5), "offline": (0, 0, None)}
METRICS = ("queries", "details", "candidates")


def preview(mode, used, planned):
    if any(n < 0 for n in (*used, *planned)):
        raise ValueError("Counts must be nonnegative")
    metrics = {}
    exceeded = []
    for key, cap, previous, batch in zip(METRICS, LIMITS[mode], used, planned):
        after = previous + batch
        metrics[key] = {"used": previous, "planned": batch, "limit": cap,
                        "remaining_after_batch": None if cap is None else cap - after}
        if cap is not None and after > cap:
            exceeded.append(key)
    return {"mode": mode, "fits": not exceeded, "exceeded": exceeded, "metrics": metrics}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=LIMITS, default="standard")
    parser.add_argument("--used", nargs=3, type=int, metavar=("QUERIES", "DETAILS", "CANDIDATES"), default=(0, 0, 0))
    parser.add_argument("--plan", nargs=3, type=int, metavar=("QUERIES", "DETAILS", "CANDIDATES"), required=True)
    args = parser.parse_args()
    try:
        result = preview(args.mode, args.used, args.plan)
    except ValueError as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2))
    return 0 if result["fits"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
