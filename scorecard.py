#!/usr/bin/env python3
"""Weighted supplier scorecard.

Scores every supplier on the criteria that decide where the next order goes,
normalises each criterion to 0-100 so different units can be added up, and
ranks the result. A sensitivity pass shows how much the ranking depends on the
price weighting.

Usage:
    python3 scorecard.py
    python3 scorecard.py --sensitivity-price-weight 0.40
"""
from __future__ import annotations

import argparse
import csv

# criterion -> (weight, direction, column in suppliers.csv)
CRITERIA = {
    "price": (0.30, "lower", "unit_cost_index"),
    "lead_time": (0.20, "lower", "lead_time_days"),
    "fill_rate": (0.20, "higher", "fill_rate_pct"),
    "quality": (0.15, "lower", "defect_rate_pct"),
    "terms": (0.08, "higher", "payment_terms_days"),
    "responsiveness": (0.07, "lower", "response_hours"),
}

BANDS = [(80, "preferred"), (65, "approved"), (50, "watch"), (0, "review")]


def load_suppliers(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return [
            {k: (v if k in ("supplier_id", "region") else float(v)) for k, v in row.items()}
            for row in csv.DictReader(fh)
        ]


def normalise(suppliers, column, direction):
    values = [s[column] for s in suppliers]
    low, high = min(values), max(values)
    if high == low:
        return {s["supplier_id"]: 100.0 for s in suppliers}
    scored = {}
    for s in suppliers:
        span = (s[column] - low) / (high - low)
        scored[s["supplier_id"]] = 100 * (span if direction == "higher" else 1 - span)
    return scored


def score(suppliers, weights):
    normalised = {
        name: normalise(suppliers, column, direction)
        for name, (_, direction, column) in CRITERIA.items()
    }
    rows = []
    for s in suppliers:
        parts = {name: normalised[name][s["supplier_id"]] for name in CRITERIA}
        total = sum(parts[name] * weights[name] for name in CRITERIA)
        band = next(label for threshold, label in BANDS if total >= threshold)
        rows.append({**s, "score": total, "band": band, **{f"score_{k}": v for k, v in parts.items()}})
    rows.sort(key=lambda r: r["score"], reverse=True)
    for position, row in enumerate(rows, start=1):
        row["rank"] = position
    return rows


def band_counts(rows):
    counts = {}
    for row in rows:
        counts[row["band"]] = counts.get(row["band"], 0) + 1
    return counts


def report(rows, weights):
    header = (
        f"{'Rank':<5}{'Supplier':<12}{'Region':<14}{'Score':>7}{'Band':>11}"
        f"{'Price':>7}{'Lead':>7}{'Fill':>7}{'Qual':>7}"
    )
    print("Weights: " + ", ".join(f"{k} {v:.0%}" for k, v in weights.items()) + "\n")
    print(header)
    print("-" * len(header))
    for row in rows:
        print(
            f"{row['rank']:<5}{row['supplier_id']:<12}{row['region']:<14}{row['score']:>7.1f}"
            f"{row['band']:>11}{row['score_price']:>7.0f}{row['score_lead_time']:>7.0f}"
            f"{row['score_fill_rate']:>7.0f}{row['score_quality']:>7.0f}"
        )
    print()
    for band, count in band_counts(rows).items():
        print(f"  {band}: {count}")
    top = rows[0]
    weak = min(CRITERIA, key=lambda name: top[f"score_{name}"])
    print(f"\nTop supplier {top['supplier_id']} is weakest on {weak} "
          f"({top[f'score_{weak}']:.0f}/100) - that is the conversation to have at the next review.")


def sensitivity(rows, weights, price_weight):
    adjusted = dict(weights)
    delta = price_weight - weights["price"]
    adjusted["price"] = price_weight
    others = [k for k in adjusted if k != "price"]
    pool = sum(adjusted[k] for k in others)
    for k in others:
        adjusted[k] = adjusted[k] * (1 - delta) if delta > 0 else adjusted[k] * (1 + abs(delta) / pool)
    total = sum(adjusted.values())
    adjusted = {k: v / total for k, v in adjusted.items()}
    rescored = score([{k: v for k, v in r.items() if not k.startswith("score_") and k not in ("rank", "band")}
                      for r in rows], adjusted)
    before = {r["supplier_id"]: r["rank"] for r in rows}
    after = {r["supplier_id"]: r["rank"] for r in rescored}
    print(f"\nSensitivity: price weight {weights['price']:.0%} -> {adjusted['price']:.0%}")
    moves = [(s, before[s], after[s]) for s in before if before[s] != after[s]]
    if not moves:
        print("  Ranking does not change.")
    for supplier, old, new in sorted(moves, key=lambda m: m[2]):
        print(f"  {supplier}: rank {old} -> {new}")


def write_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        for row in rows:
            writer.writerow({k: (round(v, 2) if isinstance(v, float) else v) for k, v in row.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--suppliers", default="suppliers.csv")
    parser.add_argument("--sensitivity-price-weight", type=float, default=0.40)
    parser.add_argument("--output", default="scorecard.csv")
    args = parser.parse_args()

    suppliers = load_suppliers(args.suppliers)
    weights = {name: spec[0] for name, spec in CRITERIA.items()}
    rows = score(suppliers, weights)
    report(rows, weights)
    sensitivity(rows, weights, args.sensitivity_price_weight)
    write_csv(rows, args.output)
    print(f"\nWritten to {args.output}")


if __name__ == "__main__":
    main()
