"""
main.py - Mini-Courier Planner (Entry Point)
=============================================
Student : Anshuman Jha (Roll No: 2501010110)
Course  : Design & Analysis of Algorithms (ETCCDA302)
Faculty : Dr. Shweta Agarwal

Runs all five phases in sequence and produces a consolidated output.

Usage:
    python main.py                        # run all phases with default small dataset
    python main.py --large                # also run Phase 2 on the 30-parcel dataset
    python main.py --input parcels.json   # run using an unseen JSON dataset
    python main.py --capacity 15          # override van capacity (kg)
"""

import argparse
import json

from data import PARCELS_SMALL, PARCELS_LARGE, CAPACITY_KG
from phase1_design import display_design
from phase2_sorting_knapsack import run_phase2
from phase3_graph_route import run_phase3
from phase4_performance import run_phase4
from phase5_report import run_phase5


def load_custom_parcels(path):
    """Load an unseen parcel dataset from a JSON file (list of parcel dicts)."""
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, list):
        raise ValueError("Custom dataset JSON must be a list of parcel objects.")
    return data


def parse_args():
    parser = argparse.ArgumentParser(description="Mini-Courier Planner (DAA Capstone)")
    parser.add_argument("--large", action="store_true",
                        help="Also evaluate Phase 2 on the 30-parcel dataset")
    parser.add_argument("--input", type=str, default=None,
                        help="Path to an unseen JSON parcel dataset")
    parser.add_argument("--capacity", type=int, default=CAPACITY_KG,
                        help=f"Van capacity in kg (default: {CAPACITY_KG})")
    return parser.parse_args()


def main():
    args = parse_args()

    if args.input:
        parcels = load_custom_parcels(args.input)
        label = f"Custom Dataset ({args.input}, {len(parcels)} parcels)"
    else:
        parcels = PARCELS_SMALL
        label = f"Small Dataset ({len(parcels)} parcels)"

    print("\n" + "=" * 65)
    print("  MINI-COURIER PLANNER - DAA Capstone Assignment")
    print("  Student: Anshuman Jha | Roll No: 2501010110")
    print("  K.R. Mangalam University | ETCCDA302 | Dr. Shweta Agarwal")
    print("=" * 65 + "\n")

    # -- Phase 1 ---------------------------------------------------
    display_design(parcels=parcels, capacity=args.capacity)

    # -- Phase 2 ---------------------------------------------------
    sorted_p, selected_p = run_phase2(
        parcels=parcels,
        capacity=args.capacity,
        label=label,
    )

    if args.large and not args.input:
        run_phase2(
            parcels=PARCELS_LARGE,
            capacity=args.capacity,
            label=f"Large Dataset ({len(PARCELS_LARGE)} parcels)",
        )

    # -- Phase 3 ---------------------------------------------------
    graph, route, total_dist = run_phase3(selected_p)

    # -- Phase 4 ---------------------------------------------------
    sizes, runtimes = run_phase4()

    # -- Phase 5 ---------------------------------------------------
    run_phase5(
        sorted_p, selected_p, graph, route, total_dist, sizes, runtimes,
        input_count=len(parcels), capacity=args.capacity,
    )

    print("=" * 65)
    print("  All phases complete! Charts: runtime_chart.png & runtime_chart.svg")
    print("=" * 65 + "\n")


if __name__ == "__main__":
    main()
