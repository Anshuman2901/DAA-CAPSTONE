"""
phase5_report.py - Phase 5: Final Report and Demonstration
==========================================================
Prints a formatted final summary report covering all phases,
with result traces, complexity analysis, and submission checklist.
"""

from data import PARCELS_SMALL, CAPACITY_KG, GRAPH_NODES


def run_phase5(sorted_parcels, selected_parcels, graph, route, total_dist,
               sizes, runtimes, input_count=None, capacity=None):
    if input_count is None:
        input_count = len(sorted_parcels)
    if capacity is None:
        capacity = CAPACITY_KG

    print("=" * 65)
    print("  PHASE 5 - FINAL REPORT AND DEMONSTRATION")
    print("=" * 65)

    # -- Project overview -------------------------------------------
    print("""
  PROJECT    : Mini-Courier Planner
  STUDENT    : Anshuman Jha (Roll No: 2501010110)
  COURSE     : Design & Analysis of Algorithms (ETCCDA302)
  PROGRAMME  : B.Tech CSE & Specializations
  FACULTY    : Dr. Shweta Agarwal
  UNIVERSITY : K.R. Mangalam University, Gurugram, Haryana
  LANGUAGE   : Python 3
  ---------------------------------------------------------------
  SYSTEM OVERVIEW
  ---------------
  The Mini-Courier Planner simulates an intelligent parcel delivery
  system built in five integrated phases:

    Phase 1 -> Problem design: attributes, graph, integration plan
    Phase 2 -> Sorting + 0-1 Knapsack DP (parcel prioritization)
    Phase 3 -> Dijkstra shortest paths + Nearest-Neighbour TSP route
    Phase 4 -> Correctness tests & runtime benchmarking
    Phase 5 -> Final consolidated report (this module)
    """)

    # -- Phase 2 results --------------------------------------------
    print("  -- PHASE 2 RESULTS --")
    print(f"  Input parcels          : {input_count}")
    print(f"  Van capacity           : {capacity} kg")
    print("  Sorted by              : (priority ASC, deadline ASC, value DESC)")
    top3 = sorted_parcels[:3]
    print("  Top-3 priority parcels : "
          + ", ".join(f"{p['id']}(p={p['priority']},d={p['deadline']})"
                      for p in top3))
    sel_wt = sum(p["weight"] for p in selected_parcels)
    sel_val = sum(p["value"] for p in selected_parcels)
    print(f"  Knapsack selection     : {len(selected_parcels)} parcels "
          f"| {sel_wt}/{capacity} kg | {sel_val} pts")
    print("  Selected IDs           : "
          + ", ".join(p["id"] for p in selected_parcels))

    # -- Phase 3 results --------------------------------------------
    print("\n  -- PHASE 3 RESULTS --")
    route_names = " -> ".join(GRAPH_NODES.get(n, str(n)) for n in route)
    print(f"  Delivery route : {route_names}")
    print(f"  Total distance : {total_dist:.1f} km")
    stops = max(0, len(route) - 2)
    print(f"  Stops visited  : {stops} delivery points (start & end at Depot)")

    # -- Phase 4 results --------------------------------------------
    print("\n  -- PHASE 4 RUNTIME SUMMARY --")
    print(f"  {'Algorithm':<15} " + "  ".join(f"n={s:<5}" for s in sizes))
    print("  " + "-" * 65)
    for algo, times in runtimes.items():
        row = "  ".join(f"{t:7.3f}ms" for t in times)
        print(f"  {algo:<15} {row}")

    # -- Complexity table -------------------------------------------
    print("""
  -- COMPLEXITY ANALYSIS --
  +-----------------+--------------------+--------------+
  | Algorithm       | Time Complexity    | Space        |
  +-----------------+--------------------+--------------+
  | Merge Sort      | O(n log n)         | O(n)         |
  | Quick Sort      | O(n log n) avg     | O(log n) avg |
  | 0-1 Knapsack DP | O(n x W)           | O(n x W)     |
  | Dijkstra        | O((V+E) log V)     | O(V)         |
  | TSP NN approx   | O(V(V+E) log V)    | O(V)         |
  +-----------------+--------------------+--------------+""")

    # -- Conclusions & Result Explanation ---------------------------
    print("""
  -- RESULT EXPLANATION & CONCLUSIONS --
  * Merge Sort is chosen as the primary sorter for O(n log n) worst-case
    guarantees and stability; Quick Sort matches the output order and runs
    faster in practice due to in-place cache locality.
  * 0-1 Knapsack DP selects the exact maximum-value subset within the
    10 kg van limit (e.g., P01+P02+P06 = 10 kg, 310 pts), outperforming
    naive greedy-by-priority selection while breaking value ties in favour
    of higher-priority parcels.
  * Phase 3 routes the van strictly through the destinations required by
    the selected parcels, using Dijkstra's shortest-path distances (e.g.,
    1 -> 2 -> 3 -> 4 at 6 km instead of direct 8 km) before applying the
    Nearest-Neighbour TSP heuristic.
  * Phase 4 tests confirm all correctness invariants, while the runtime
    charts (runtime_chart.png / runtime_chart.svg) show sorting and DP
    growing with parcel count n while fixed-graph routing stays constant.

  -- SUBMISSION CHECKLIST --
  [OK] Source code       - all 7 Python files
  [OK] Sample datasets   - data.py (small & large) + --input support
  [OK] Documentation     - README.md + inline docstrings
  [OK] Runtime charts    - runtime_chart.png & runtime_chart.svg
  [OK] Correctness tests - automated assertions in phase4_performance.py
    """)
    print("[OK] Phase 5 complete. Full report printed.\n")


if __name__ == "__main__":
    from phase2_sorting_knapsack import run_phase2
    from phase3_graph_route import run_phase3
    from phase4_performance import run_phase4

    sorted_p, selected_p = run_phase2(PARCELS_SMALL, CAPACITY_KG, "Small")
    graph, route, tdist = run_phase3(selected_p)
    sizes, runtimes = run_phase4()
    run_phase5(sorted_p, selected_p, graph, route, tdist, sizes, runtimes,
               input_count=len(PARCELS_SMALL), capacity=CAPACITY_KG)
