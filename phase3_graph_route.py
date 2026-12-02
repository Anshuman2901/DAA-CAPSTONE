"""
phase3_graph_route.py - Phase 3: Route Maker and Graph Processing
=================================================================
1. Build an undirected weighted graph (adjacency list)
2. Dijkstra's Algorithm - single-source shortest paths
3. Nearest-Neighbour TSP Approximation - full delivery tour for the
   destinations of the parcels selected in Phase 2
"""

import heapq
from data import GRAPH_NODES, GRAPH_EDGES


# ---------------------------------------------------------------------------
# GRAPH REPRESENTATION
# ---------------------------------------------------------------------------

def build_graph(nodes, edges):
    """
    Build an undirected adjacency list from an edge list.

    Parameters
    ----------
    nodes : dict  {node_id: name}
    edges : list  [(u, v, weight), ...]

    Returns
    -------
    graph : dict  {node_id: [(neighbour, weight), ...]}
    """
    graph = {node: [] for node in nodes}
    for u, v, w in edges:
        graph[u].append((v, w))
        graph[v].append((u, w))
    return graph


# ---------------------------------------------------------------------------
# DIJKSTRA'S ALGORITHM
# ---------------------------------------------------------------------------

def dijkstra(graph, source):
    """
    Dijkstra's shortest-path algorithm using a min-heap.

    Time Complexity : O((V + E) log V)
    Space Complexity: O(V)
    """
    dist = {node: float("inf") for node in graph}
    prev = {node: None for node in graph}
    dist[source] = 0

    pq = [(0, source)]
    while pq:
        d_u, u = heapq.heappop(pq)
        if d_u > dist[u]:
            continue

        for v, w in graph[u]:
            alt = dist[u] + w
            if alt < dist[v]:
                dist[v] = alt
                prev[v] = u
                heapq.heappush(pq, (alt, v))

    return dist, prev


def reconstruct_path(prev, source, target):
    """Walk backwards through prev-pointers to build path source -> target."""
    path = []
    node = target
    while node is not None:
        path.append(node)
        node = prev[node]
    path.reverse()
    if path and path[0] == source:
        return path
    return []


# ---------------------------------------------------------------------------
# NEAREST-NEIGHBOUR TSP APPROXIMATION
# ---------------------------------------------------------------------------

def nearest_neighbour_tsp(graph, nodes_to_visit, start=0):
    """
    Nearest-Neighbour greedy TSP approximation.

    Starting from `start`, always move to the closest unvisited delivery
    stop (using Dijkstra shortest-path distances), then return to `start`.

    Time Complexity : O(V * (V + E) log V) (up to V Dijkstra runs)
    """
    to_visit = set(nodes_to_visit) - {start}
    if not to_visit:
        return [start], 0.0

    route = [start]
    current = start
    total = 0.0

    while to_visit:
        dist, _ = dijkstra(graph, current)
        nearest = min(sorted(to_visit), key=lambda n: dist[n])
        if dist[nearest] == float("inf"):
            raise ValueError(f"Delivery node {nearest} is unreachable from node {current}")
        total += dist[nearest]
        route.append(nearest)
        to_visit.discard(nearest)
        current = nearest

    dist_home, _ = dijkstra(graph, current)
    if dist_home[start] == float("inf"):
        raise ValueError(f"Depot {start} is unreachable from node {current}")
    total += dist_home[start]
    route.append(start)

    return route, total


# ---------------------------------------------------------------------------
# DISPLAY HELPERS
# ---------------------------------------------------------------------------

def run_phase3(selected_parcels=None):
    print("=" * 65)
    print("  PHASE 3 - ROUTE MAKER AND GRAPH PROCESSING")
    print("=" * 65)

    graph = build_graph(GRAPH_NODES, GRAPH_EDGES)

    # -- Print adjacency list ---------------------------------------
    print("\n  Graph Adjacency List:")
    for node, neighbours in graph.items():
        nbr_str = ", ".join(f"{GRAPH_NODES[v]}({w}km)" for v, w in neighbours)
        print(f"  {GRAPH_NODES[node]:<15} -> {nbr_str}")

    # -- Dijkstra from Depot ----------------------------------------
    source = 0
    dist, prev = dijkstra(graph, source)

    print(f"\n  Dijkstra Shortest Paths from '{GRAPH_NODES[source]}':")
    print(f"  {'Destination':<18} {'Distance':<12} {'Path'}")
    print("  " + "-" * 60)
    for node in sorted(GRAPH_NODES):
        if node == source:
            continue
        path = reconstruct_path(prev, source, node)
        path_str = " -> ".join(GRAPH_NODES[n] for n in path)
        d = dist[node]
        d_str = f"{d} km" if d != float("inf") else "inf"
        print(f"  {GRAPH_NODES[node]:<18} {d_str:<12} {path_str}")

    # -- Determine delivery stops from Phase 2 selected parcels -----
    parcels_at_node = {}
    if selected_parcels is not None:
        for p in selected_parcels:
            dest = p.get("destination")
            if dest in GRAPH_NODES and dest != source:
                parcels_at_node.setdefault(dest, []).append(p["id"])
        delivery_nodes = sorted(parcels_at_node.keys())
        mode_note = "Selected Parcels' Destinations (from Phase 2)"
    else:
        delivery_nodes = [n for n in GRAPH_NODES if n != source]
        mode_note = "All Customer Nodes (Standalone Mode)"

    route, total_dist = nearest_neighbour_tsp(graph, delivery_nodes, start=source)

    print(f"\n  TSP Target Stops ({mode_note}):")
    if delivery_nodes:
        print("  " + ", ".join(f"{n} ({GRAPH_NODES[n]})" for n in delivery_nodes))
    else:
        print("  None (no parcels selected)")

    print("\n  Nearest-Neighbour TSP Delivery Route:")
    route_str = " -> ".join(GRAPH_NODES[n] for n in route)
    print(f"  {route_str}")

    # -- Leg-by-leg shortest path trace & drop-offs -----------------
    if len(route) > 1:
        print("\n  Leg-by-Leg Shortest-Path Breakdown:")
        print(f"  {'Leg':<26} {'Road Path (Dijkstra)':<44} {'Dist':<8} {'Drop-Off'}")
        print("  " + "-" * 94)
        cumulative = 0.0
        for idx in range(len(route) - 1):
            u, v = route[idx], route[idx + 1]
            d_u, p_u = dijkstra(graph, u)
            seg_path = reconstruct_path(p_u, u, v)
            seg_dist = d_u[v]
            cumulative += seg_dist
            leg_lbl = f"{GRAPH_NODES[u]} -> {GRAPH_NODES[v]}"
            road_lbl = " -> ".join(GRAPH_NODES[x] for x in seg_path)
            dropped = ", ".join(parcels_at_node.get(v, [])) or ("Return to Depot" if v == source else "Drop")
            print(f"  {leg_lbl:<26} {road_lbl:<44} {seg_dist:<5} km  {dropped}")

    print(f"\n  Total route distance : {total_dist:.1f} km")
    print("\n[OK] Phase 3 complete.\n")
    return graph, route, total_dist


if __name__ == "__main__":
    run_phase3()
