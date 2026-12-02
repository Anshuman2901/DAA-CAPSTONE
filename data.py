"""
data.py - Sample datasets for the Mini-Courier Planner
======================================================
Provides parcel records (including delivery destinations) and a weighted
graph of delivery points.
"""

# ---------------------------------------------------------------------------
# Parcel records
# Each parcel: id, weight (kg), value (pts), deadline (hours), priority (1=high),
#              destination (node id in GRAPH_NODES)
# ---------------------------------------------------------------------------
PARCELS_SMALL = [
    {"id": "P01", "weight": 2, "value": 60,  "deadline": 3, "priority": 1, "destination": 1},
    {"id": "P02", "weight": 3, "value": 100, "deadline": 5, "priority": 2, "destination": 4},
    {"id": "P03", "weight": 1, "value": 30,  "deadline": 2, "priority": 1, "destination": 2},
    {"id": "P04", "weight": 4, "value": 120, "deadline": 8, "priority": 3, "destination": 5},
    {"id": "P05", "weight": 2, "value": 50,  "deadline": 4, "priority": 2, "destination": 3},
    {"id": "P06", "weight": 5, "value": 150, "deadline": 6, "priority": 3, "destination": 6},
    {"id": "P07", "weight": 1, "value": 20,  "deadline": 1, "priority": 1, "destination": 2},
    {"id": "P08", "weight": 3, "value": 90,  "deadline": 7, "priority": 2, "destination": 5},
]

PARCELS_LARGE = [
    {
        "id": f"P{i:02d}",
        "weight": (i % 7) + 1,
        "value": ((i * 17) % 100) + 20,
        "deadline": (i % 10) + 1,
        "priority": (i % 3) + 1,
        "destination": ((i - 1) % 6) + 1,
    }
    for i in range(1, 31)
]

CAPACITY_KG = 10   # van capacity

# ---------------------------------------------------------------------------
# Delivery graph
# Nodes: depot (0) + 6 delivery locations (1-6)
# Edges: (u, v, distance_km)
# ---------------------------------------------------------------------------
GRAPH_NODES = {
    0: "Depot",
    1: "Alpha St",
    2: "Beta Ave",
    3: "Gamma Rd",
    4: "Delta Blvd",
    5: "Epsilon Ln",
    6: "Zeta Dr",
}

GRAPH_EDGES = [
    (0, 1, 4),
    (0, 2, 2),
    (0, 3, 7),
    (1, 2, 1),
    (1, 3, 5),
    (1, 4, 8),
    (2, 3, 3),
    (2, 5, 6),
    (3, 4, 2),
    (3, 6, 4),
    (4, 5, 1),
    (4, 6, 5),
    (5, 6, 3),
]
