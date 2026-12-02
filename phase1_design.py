"""
phase1_design.py - Phase 1: Courier Problem Design and Planning
===============================================================
Displays the system design: problem definition, parcel attributes,
graph structure, algorithm selection, suitability justification,
and end-to-end integration pipeline.
"""

from data import PARCELS_SMALL, GRAPH_NODES, GRAPH_EDGES, CAPACITY_KG


def display_design(parcels=None, capacity=None):
    """Print Phase 1 problem specification, data design, and architecture."""
    if parcels is None:
        parcels = PARCELS_SMALL
    if capacity is None:
        capacity = CAPACITY_KG

    print("=" * 65)
    print("  PHASE 1 - COURIER PROBLEM DESIGN AND PLANNING")
    print("=" * 65)

    # -- Problem Definition ------------------------------------------
    print("\n[PROBLEM STATEMENT]")
    print("  Given a set of parcels (weight, value, deadline, priority,")
    print("  destination) and a weighted city road graph, compute:")
    print("    1. Prioritized parcel order (Sorting)")
    print("    2. Optimal packing plan within van capacity (0-1 Knapsack DP)")
    print("    3. Shortest delivery route visiting selected destinations")
    print("       and returning to Depot (Dijkstra + Nearest-Neighbour TSP)")

    # -- Parcel attributes -------------------------------------------
    print("\n[PARCEL ATTRIBUTES]")
    print(f"  {'ID':<6} {'Wt(kg)':<8} {'Val(pts)':<10} "
          f"{'Dead(h)':<9} {'Prio':<6} {'Destination'}")
    print("  " + "-" * 58)
    for p in parcels:
        dest_id = p.get("destination", 0)
        dest_name = GRAPH_NODES.get(dest_id, f"Node {dest_id}")
        print(f"  {p['id']:<6} {p['weight']:<8} {p['value']:<10} "
              f"{p['deadline']:<9} {p['priority']:<6} {dest_id} ({dest_name})")

    print(f"\n  Van Capacity : {capacity} kg")

    # -- Graph structure ---------------------------------------------
    print("\n[DELIVERY GRAPH NODES]")
    for node_id, name in GRAPH_NODES.items():
        role = "Depot (Start/End)" if node_id == 0 else "Customer Delivery Point"
        print(f"  Node {node_id}: {name:<14} [{role}]")

    print("\n[EDGES (Undirected Weighted Roads)]")
    for u, v, d in GRAPH_EDGES:
        print(f"  {GRAPH_NODES[u]:<15} <->  {GRAPH_NODES[v]:<15} : {d} km")

    # -- Algorithm selection & suitability ---------------------------
    print("\n[ALGORITHM SELECTION & SUITABILITY]")
    plan = [
        ("Phase 2 - Sorting",
         "Merge Sort & Quick Sort",
         "O(n log n) stable ordering by priority & deadline"),
        ("Phase 2 - Box Filling",
         "0-1 Knapsack DP",
         "Exact optimal subset for indivisible parcels"),
        ("Phase 3 - Shortest Path",
         "Dijkstra (Min-Heap)",
         "Optimal paths on non-negative road weights"),
        ("Phase 3 - Route Tour",
         "Nearest-Neighbour TSP",
         "Fast heuristic for NP-hard multi-stop tour"),
        ("Phase 4 - Benchmark",
         "perf_counter + Tests",
         "Verifies correctness & compares empirical scaling"),
    ]
    print(f"  {'Stage':<24} {'Algorithm':<25} {'Justification'}")
    print("  " + "-" * 94)
    for stage, algo, reason in plan:
        print(f"  {stage:<24} {algo:<25} {reason}")

    # -- End-to-End Integration Flow ---------------------------------
    print("\n[INTEGRATION PIPELINE]")
    print("  [Input Parcels + Road Graph]")
    print("         |")
    print("         v")
    print("  [Phase 2a: Merge Sort / Quick Sort]  --> Orders by (priority, deadline, -value)")
    print("         |")
    print("         v")
    print("  [Phase 2b: 0-1 Knapsack DP]          --> Selects max-value parcels <= capacity")
    print("         |")
    print("         v  (extract unique destination nodes of selected parcels)")
    print("  [Phase 3: Dijkstra + NN-TSP]         --> Computes shortest paths & delivery tour")
    print("         |")
    print("         v")
    print("  [Phase 4 & 5: Tests, Chart, Report]  --> Validates, benchmarks, summarizes")

    print("\n[OK] Phase 1 complete.\n")


if __name__ == "__main__":
    display_design()
