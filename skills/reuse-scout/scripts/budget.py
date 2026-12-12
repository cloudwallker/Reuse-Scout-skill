"""Preview a batch of research operations against Reuse Scout's mode limits."""
import argparse
import json

LIMITS = {"quick": (3, 5, 2), "standard": (6, 12, 3), "deep": (12, 24, 5), "offline": (0, 0, None)}
METRICS = ("queries", "details", "candidates")


def preview(mode, used, planned):
    if len(used) != len(METRICS) or len(planned) != len(METRICS):
        raise ValueError("Supply query, detail and candidate counts for each batch")
    if any(type(n) is not int or n < 0 for n in (*used, *planned)):
        raise ValueError("Counts must be nonnegative")
    metrics = {}
    exceeded = []
    capacities = {}
    for key, cap, previous, batch in zip(METRICS, LIMITS[mode], used, planned):
        after = previous + batch
        metrics[key] = {"used": previous, "planned": batch, "limit": cap,
                        "remaining_after_batch": None if cap is None else cap - after}
        if cap is not None and batch:
            capacities[key] = max(0, cap - previous) // batch
        if cap is not None and after > cap:
            exceeded.append(key)
    over_budget = [k for k, item in metrics.items()
                   if item["limit"] is not None and item["used"] > item["limit"]]
    batches = 0 if over_budget else min(capacities.values(), default=None)
    return {"mode": mode, "fits": not exceeded, "exceeded": exceeded, "metrics": metrics,
            "max_batches": batches,
            "limiting_metrics": over_budget or [k for k, n in capacities.items() if n == batches]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=LIMITS, default="standard")
    parser.add_argument("--used", nargs=3, type=int, metavar=("QUERIES", "DETAILS", "CANDIDATES"), default=(0, 0, 0))
    parser.add_argument("--plan", nargs=3, type=int, metavar=("QUERIES", "DETAILS", "CANDIDATES"), required=True)
    parser.add_argument("--compare", action="store_true",
                        help="Show which online modes fit without changing the selected mode")
    args = parser.parse_args()
    try:
        result = preview(args.mode, args.used, args.plan)
    except ValueError as exc:
        parser.error(str(exc))
    if args.compare:
        choices = {}
        for mode in ("quick", "standard", "deep"):
            candidate = preview(mode, args.used, args.plan)
            choices[mode] = {key: candidate[key] for key in ("fits", "exceeded", "max_batches")}
        result["online_modes"] = choices
        result["smallest_fitting_mode"] = next((key for key, data in choices.items() if data["fits"]), None)
    print(json.dumps(result, indent=2))
    return 0 if result["fits"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
