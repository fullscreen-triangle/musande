"""
run_validation.py — randomized sweep over concrete contact graphs.

Runs every validator on every generated instance and aggregates to JSON.
Exit code is 0 iff every check on every instance passed.

Usage
-----
    python run_validation.py
    python run_validation.py --instances 500 --seed 7
    python run_validation.py --out validation_results.json
"""

from __future__ import annotations

import argparse
import json
import random
import sys
import time
from collections import defaultdict
from typing import Dict, List

from trace import random_contact_graph
from validators import ALL_VALIDATORS


def run_instance(idx: int, rng: random.Random) -> Dict:
    n_items = rng.randint(4, 11)
    contact_prob = rng.choice([0.25, 0.35, 0.45, 0.6])
    floor = rng.choice([0.5, 1.0, 1.5])
    wmax = floor + rng.choice([2.0, 4.0, 6.0])

    cg = random_contact_graph(
        n_items=n_items, rng=rng, floor=floor,
        contact_prob=contact_prob, wmax=wmax,
    )

    out = {
        "index": idx,
        "params": {
            "n_items": n_items, "contact_prob": contact_prob,
            "floor": floor, "wmax": wmax,
            "n_edges": len(cg.edges),
        },
        "validators": [],
    }
    for fn in ALL_VALIDATORS:
        try:
            r = fn(cg, rng)
        except Exception as exc:  # a raised exception is a failure, not a crash
            r = {"name": fn.__name__, "passed": False, "checks": 0,
                 "failures": [{"check": "exception", "detail": repr(exc)}],
                 "evidence": {}}
        out["validators"].append(r)
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--instances", type=int, default=300)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--out", type=str, default="validation_results.json")
    args = ap.parse_args()

    rng = random.Random(args.seed)
    t0 = time.time()

    instances: List[Dict] = []
    for i in range(args.instances):
        instances.append(run_instance(i, rng))

    # aggregate
    agg: Dict[str, Dict] = defaultdict(
        lambda: {"checks": 0, "passed_instances": 0, "failed_instances": 0,
                 "failures": []}
    )
    total_checks = 0
    total_failures = 0
    for inst in instances:
        for r in inst["validators"]:
            a = agg[r["name"]]
            a["checks"] += r["checks"]
            total_checks += r["checks"]
            if r["passed"]:
                a["passed_instances"] += 1
            else:
                a["failed_instances"] += 1
                total_failures += len(r["failures"])
                if len(a["failures"]) < 5:
                    a["failures"].append(
                        {"instance": inst["index"], "detail": r["failures"][:3]}
                    )

    elapsed = time.time() - t0
    all_passed = total_failures == 0

    report = {
        "meta": {
            "paper": "The Trace Calculus: Residue Propagation, Sufficient "
                     "Individuation, and the Fixed-Point Character of a Catalogue",
            "instances": args.instances,
            "seed": args.seed,
            "total_checks": total_checks,
            "total_failures": total_failures,
            "all_passed": all_passed,
            "elapsed_seconds": round(elapsed, 2),
        },
        "by_validator": {k: v for k, v in sorted(agg.items())},
        "instances": instances,
    }

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    # console summary
    print(f"instances     : {args.instances}   seed {args.seed}")
    print(f"total checks  : {total_checks:,}")
    print(f"total failures: {total_failures}")
    print(f"elapsed       : {elapsed:.2f}s")
    print()
    print(f"{'validator':<24} {'checks':>10} {'pass':>6} {'fail':>6}")
    print("-" * 50)
    for name, a in sorted(agg.items()):
        print(f"{name:<24} {a['checks']:>10,} "
              f"{a['passed_instances']:>6} {a['failed_instances']:>6}")
    print("-" * 50)
    print("ALL PASS" if all_passed else "FAILURES PRESENT")
    print(f"written: {args.out}")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
