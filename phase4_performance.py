"""
phase4_performance.py - Phase 4: Performance Testing and Optimization
=====================================================================
1. Automated correctness test suite (unit + integration assertions)
2. Parcel-scaling runtime benchmark (n = 10, 50, 100, 500, 1000)
3. Graph-scaling runtime benchmark for Dijkstra & TSP-NN (V = 7..50)
4. Generates both runtime_chart.svg and runtime_chart.png (zero external deps
   required, uses matplotlib if available or pure-Python PNG fallback).
"""

import math
import struct
import time
import random
import zlib

from phase2_sorting_knapsack import sort_key, merge_sort, quick_sort, knapsack_dp
from phase3_graph_route import build_graph, dijkstra, nearest_neighbour_tsp
from data import PARCELS_SMALL, GRAPH_NODES, GRAPH_EDGES, CAPACITY_KG


# ---------------------------------------------------------------------------
# CORRECTNESS TEST CASES
# ---------------------------------------------------------------------------

def run_correctness_tests():
    """Run unit and integration assertions and print pass/fail evidence."""
    print("\n  CORRECTNESS TEST SUITE")
    print("  " + "-" * 58)
    tests_passed = 0

    # Test 1: Sorting correctness & edge cases
    assert merge_sort([]) == [] and quick_sort([]) == []
    single = [PARCELS_SMALL[0]]
    assert merge_sort(single) == single and quick_sort(single) == single
    ms = merge_sort(PARCELS_SMALL)
    qs = quick_sort(PARCELS_SMALL)
    assert [p["id"] for p in ms] == [p["id"] for p in qs], "Merge/Quick mismatch"
    keys = [sort_key(p) for p in ms]
    assert keys == sorted(keys), "Parcels not in ascending sort_key order"
    print("  [PASS] Test 1: Merge Sort & Quick Sort order + edge cases")
    tests_passed += 1

    # Test 2: 0-1 Knapsack DP optimality & edge cases
    val, sel, _ = knapsack_dp(ms, CAPACITY_KG)
    assert val == 310, f"Expected optimal value 310, got {val}"
    assert sum(p["weight"] for p in sel) <= CAPACITY_KG
    v0, s0, _ = knapsack_dp(ms, 0)
    assert v0 == 0 and s0 == []
    heavy = [{"id": "H1", "weight": 20, "value": 500, "deadline": 1, "priority": 1, "destination": 1}]
    vh, sh, _ = knapsack_dp(heavy, 10)
    assert vh == 0 and sh == []
    print("  [PASS] Test 2: 0-1 Knapsack DP optimality (310 pts) & capacity bounds")
    tests_passed += 1

    # Test 3: Dijkstra shortest paths on reference graph
    graph = build_graph(GRAPH_NODES, GRAPH_EDGES)
    dist, _ = dijkstra(graph, 0)
    assert dist[0] == 0
    assert dist[1] == 3, f"Expected 0->2->1 = 3 km, got {dist[1]}"
    assert dist[4] == 7, f"Expected 0->2->3->4 = 7 km, got {dist[4]}"
    assert dist[6] == 9, f"Expected 0->2->3->6 = 9 km, got {dist[6]}"
    print("  [PASS] Test 3: Dijkstra shortest paths (0->1=3km, 0->4=7km, 0->6=9km)")
    tests_passed += 1

    # Test 4: Nearest-Neighbour TSP tour validity
    targets = [1, 4, 6]
    route, rdist = nearest_neighbour_tsp(graph, targets, start=0)
    assert route[0] == 0 and route[-1] == 0
    assert set(route[1:-1]) == set(targets) and len(route) == len(targets) + 2
    assert rdist > 0 and math.isfinite(rdist)
    empty_route, edist = nearest_neighbour_tsp(graph, [], start=0)
    assert empty_route == [0] and edist == 0.0
    print("  [PASS] Test 4: Nearest-Neighbour TSP tour & empty-stop edge case")
    tests_passed += 1

    # Test 5: End-to-end Phase 2 -> Phase 3 integration
    sel_dests = {p["destination"] for p in sel}
    int_route, int_dist = nearest_neighbour_tsp(graph, sorted(sel_dests), start=0)
    assert sel_dests.issubset(set(int_route))
    assert int_dist > 0
    print(f"  [PASS] Test 5: End-to-end integration ({len(sel)} parcels -> {len(sel_dests)} stops, {int_dist:.1f} km)")
    tests_passed += 1

    print(f"  All {tests_passed}/{tests_passed} correctness tests passed.\n")
    return tests_passed


# ---------------------------------------------------------------------------
# SYNTHETIC DATASET GENERATORS & TIMING UTILITY
# ---------------------------------------------------------------------------

def generate_parcels(n, seed=42):
    """Return a list of n random parcel dicts."""
    rng = random.Random(seed)
    return [
        {
            "id":          f"P{i:04d}",
            "weight":      rng.randint(1, 10),
            "value":       rng.randint(10, 200),
            "deadline":    rng.randint(1, 20),
            "priority":    rng.randint(1, 3),
            "destination": rng.randint(1, 6),
        }
        for i in range(1, n + 1)
    ]


def generate_random_graph(num_nodes, seed=42):
    """Return (nodes, edges) for a connected random weighted graph of size num_nodes."""
    rng = random.Random(seed)
    nodes = {i: ("Depot" if i == 0 else f"Node_{i}") for i in range(num_nodes)}
    edges = []
    # Spanning chain guarantees connectivity
    for i in range(1, num_nodes):
        u = rng.randint(0, i - 1)
        edges.append((u, i, rng.randint(1, 10)))
    # Extra cross edges
    for u in range(num_nodes):
        for _ in range(2):
            v = rng.randint(0, num_nodes - 1)
            if v != u:
                edges.append((u, v, rng.randint(1, 15)))
    return build_graph(nodes, edges), list(range(1, num_nodes))


def timed_avg(func, *args, repeats=3):
    """Run func(*args) `repeats` times and return average elapsed seconds."""
    total = 0.0
    for _ in range(repeats):
        start = time.perf_counter()
        func(*args)
        total += time.perf_counter() - start
    return total / repeats


# ---------------------------------------------------------------------------
# PERFORMANCE TESTS
# ---------------------------------------------------------------------------

def run_phase4():
    print("=" * 65)
    print("  PHASE 4 - PERFORMANCE TESTING AND OPTIMIZATION")
    print("=" * 65)

    run_correctness_tests()

    sizes = [10, 50, 100, 500, 1000]
    graph = build_graph(GRAPH_NODES, GRAPH_EDGES)
    delivery = [nd for nd in GRAPH_NODES if nd != 0]

    runtimes = {
        "Merge Sort":  [],
        "Quick Sort":  [],
        "Knapsack DP": [],
        "Dijkstra":    [],
        "TSP NN":      [],
    }

    print("  PARCEL-SCALING BENCHMARK (avg of 3 runs, fixed 7-node graph)")
    print(f"  {'Size':<8} {'MergeSort(ms)':<16} {'QuickSort(ms)':<16} "
          f"{'Knapsack(ms)':<15} {'Dijkstra(ms)':<14} {'TSP-NN(ms)'}")
    print("  " + "-" * 80)

    for n in sizes:
        parcels = generate_parcels(n)
        t_ms  = timed_avg(merge_sort, parcels) * 1000
        t_qs  = timed_avg(quick_sort, parcels) * 1000
        t_kn  = timed_avg(knapsack_dp, parcels, CAPACITY_KG) * 1000
        t_dj  = timed_avg(dijkstra, graph, 0) * 1000
        t_tsp = timed_avg(nearest_neighbour_tsp, graph, delivery, 0) * 1000

        print(f"  {n:<8} {t_ms:<16.4f} {t_qs:<16.4f} "
              f"{t_kn:<15.4f} {t_dj:<14.4f} {t_tsp:.4f}")

        runtimes["Merge Sort"].append(t_ms)
        runtimes["Quick Sort"].append(t_qs)
        runtimes["Knapsack DP"].append(t_kn)
        runtimes["Dijkstra"].append(t_dj)
        runtimes["TSP NN"].append(t_tsp)

    # -- Graph-scaling benchmark -----------------------------------
    print("\n  GRAPH-SCALING BENCHMARK (Dijkstra & TSP-NN as V grows)")
    print(f"  {'Nodes(V)':<10} {'Dijkstra(ms)':<16} {'TSP-NN(ms)'}")
    print("  " + "-" * 42)
    for v_count in [7, 15, 30, 50]:
        g_scaled, stops = generate_random_graph(v_count)
        t_d = timed_avg(dijkstra, g_scaled, 0) * 1000
        t_t = timed_avg(nearest_neighbour_tsp, g_scaled, stops, 0, repeats=1) * 1000
        print(f"  {v_count:<10} {t_d:<16.4f} {t_t:.4f}")

    # -- Optimization suggestions ----------------------------------
    print("\n  OPTIMIZATION COMMENTS & ANALYSIS")
    suggestions = [
        ("Merge Sort",
         "O(n log n) guaranteed, stable. Preferred for priority/deadline tie preservation."),
        ("Quick Sort",
         "O(n log n) avg; faster in practice due to in-place cache locality, "
         "but O(n^2) worst case. Randomized or median-of-3 pivot reduces skew."),
        ("Knapsack DP",
         "O(n x W) pseudo-polynomial. Can reduce space from O(n x W) to O(W) if "
         "only value is needed, or use branch-and-bound for huge capacities."),
        ("Dijkstra",
         "O((V+E) log V) with min-heap. On fixed V=7 graph, runtime stays ~0.02 ms; "
         "scales cleanly as V grows."),
        ("TSP NN",
         "O(V^2 log V) when running Dijkstra at each step. Precomputing an all-pairs "
         "distance matrix + 2-opt local search avoids repeated Dijkstra calls and improves route."),
    ]
    for algo, comment in suggestions:
        print(f"\n  [{algo}]")
        print(f"    {comment}")

    # -- Generate charts -------------------------------------------
    _plot_runtime_chart(sizes, runtimes)

    print("\n[OK] Phase 4 complete.\n")
    return sizes, runtimes


# ---------------------------------------------------------------------------
# CHART GENERATION (SVG + PNG)
# ---------------------------------------------------------------------------

def _plot_runtime_chart(sizes, runtimes):
    """Write runtime_chart.svg and runtime_chart.png."""
    _save_svg_chart(sizes, runtimes)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import numpy as np

        x = np.arange(len(sizes))
        width = 0.15
        _, ax = plt.subplots(figsize=(12, 6))
        for i, (label, times) in enumerate(runtimes.items()):
            ax.bar(x + i * width, times, width, label=label)
        ax.set_xlabel("Dataset Size (n parcels)")
        ax.set_ylabel("Runtime (ms)")
        ax.set_title("Algorithm Runtime Comparison - Mini-Courier Planner")
        ax.set_xticks(x + width * 2)
        ax.set_xticklabels([str(s) for s in sizes])
        ax.legend()
        ax.set_yscale("log")
        plt.tight_layout()
        plt.savefig("runtime_chart.png", dpi=150)
        plt.close()
        print("  [CHART] PNG chart saved -> runtime_chart.png (matplotlib)")
    except ImportError:
        _save_png_fallback(sizes, runtimes)


def _save_svg_chart(sizes, runtimes):
    """Pure-Python SVG grouped bar chart (log-scale Y axis)."""
    W, H = 900, 500
    pad_l, pad_r, pad_t, pad_b = 90, 20, 50, 80
    chart_w = W - pad_l - pad_r
    chart_h = H - pad_t - pad_b

    n_groups = len(sizes)
    n_bars = len(runtimes)
    group_gap = 0.25
    bwf = (1.0 - group_gap) / n_bars
    colors = ["#4C72B0", "#DD8452", "#55A868", "#C44E52", "#8172B2"]

    all_vals = [v for vals in runtimes.values() for v in vals if v > 0]
    y_lo = math.floor(math.log10(min(all_vals))) - 0.2
    y_hi = math.ceil(math.log10(max(all_vals))) + 0.2

    def to_y(val):
        lv = math.log10(max(val, 1e-9))
        frac = (lv - y_lo) / (y_hi - y_lo)
        return pad_t + chart_h * (1.0 - frac)

    group_w = chart_w / n_groups
    bar_px_w = bwf * group_w

    def bar_x(g, b):
        return pad_l + g * group_w + (group_gap / 2 + b * bwf) * group_w

    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">',
        f'<rect width="{W}" height="{H}" fill="white" stroke="#ccc"/>',
        f'<text x="{W//2}" y="30" text-anchor="middle" '
        f'font-size="15" font-family="Arial" font-weight="bold">'
        f'Algorithm Runtime Comparison - Mini-Courier Planner</text>',
    ]

    for exp in range(int(math.floor(y_lo)), int(math.ceil(y_hi)) + 1):
        yv = 10 ** exp
        yp = to_y(yv)
        if pad_t <= yp <= pad_t + chart_h:
            out.append(
                f'<line x1="{pad_l}" y1="{yp:.1f}" '
                f'x2="{pad_l+chart_w}" y2="{yp:.1f}" stroke="#ddd" stroke-width="1"/>'
            )
            lbl = f"{yv:.3f} ms" if yv < 1 else f"{yv:.1f} ms"
            out.append(
                f'<text x="{pad_l-5}" y="{yp+4:.1f}" '
                f'text-anchor="end" font-size="10" font-family="Arial">{lbl}</text>'
            )

    out.append(
        f'<text transform="rotate(-90)" x="{-(pad_t+chart_h//2)}" '
        f'y="14" text-anchor="middle" font-size="12" font-family="Arial">'
        f'Runtime (ms, log scale)</text>'
    )
    out.append(
        f'<text x="{pad_l + chart_w//2}" y="{H-10}" '
        f'text-anchor="middle" font-size="12" font-family="Arial">'
        f'Dataset Size (n parcels)</text>'
    )

    for g_idx, size in enumerate(sizes):
        for b_idx, (algo, times) in enumerate(runtimes.items()):
            val = times[g_idx]
            x0 = bar_x(g_idx, b_idx)
            y_top = to_y(val)
            bh = max((pad_t + chart_h) - y_top, 1)
            col = colors[b_idx % len(colors)]
            out.append(
                f'<rect x="{x0:.1f}" y="{y_top:.1f}" '
                f'width="{bar_px_w:.1f}" height="{bh:.1f}" '
                f'fill="{col}" opacity="0.85">'
                f'<title>{algo} n={size}: {val:.4f} ms</title></rect>'
            )
        cx = pad_l + (g_idx + 0.5) * group_w
        out.append(
            f'<text x="{cx:.1f}" y="{pad_t+chart_h+18}" '
            f'text-anchor="middle" font-size="11" font-family="Arial">n={size}</text>'
        )

    out.append(
        f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" '
        f'y2="{pad_t+chart_h}" stroke="black" stroke-width="1.5"/>'
    )
    out.append(
        f'<line x1="{pad_l}" y1="{pad_t+chart_h}" '
        f'x2="{pad_l+chart_w}" y2="{pad_t+chart_h}" stroke="black" stroke-width="1.5"/>'
    )

    lx0, ly = pad_l + 10, pad_t + chart_h + 35
    for b_idx, algo in enumerate(runtimes):
        lx = lx0 + b_idx * 160
        out.append(
            f'<rect x="{lx}" y="{ly}" width="14" height="14" '
            f'fill="{colors[b_idx % len(colors)]}" opacity="0.85"/>'
        )
        out.append(
            f'<text x="{lx+18}" y="{ly+11}" '
            f'font-size="11" font-family="Arial">{algo}</text>'
        )

    out.append("</svg>")
    with open("runtime_chart.svg", "w", encoding="utf-8") as f:
        f.write("\n".join(out))
    print("\n  [CHART] SVG chart saved -> runtime_chart.svg")


# Compact 5x7 bitmap font for pure-Python PNG text rendering
_FONT_5X7 = {
    " ": [0, 0, 0, 0, 0, 0, 0],
    "-": [0, 0, 0, 31, 0, 0, 0],
    ".": [0, 0, 0, 0, 0, 12, 12],
    "=": [0, 0, 31, 0, 31, 0, 0],
    "(": [4, 8, 16, 16, 16, 8, 4],
    ")": [16, 8, 4, 4, 4, 8, 16],
    "0": [14, 17, 19, 21, 25, 17, 14],
    "1": [4, 12, 4, 4, 4, 4, 14],
    "2": [14, 17, 1, 6, 8, 16, 31],
    "3": [31, 2, 4, 2, 1, 17, 14],
    "4": [2, 6, 10, 18, 31, 2, 2],
    "5": [31, 16, 30, 1, 1, 17, 14],
    "6": [6, 8, 16, 30, 17, 17, 14],
    "7": [31, 1, 2, 4, 8, 8, 8],
    "8": [14, 17, 17, 14, 17, 17, 14],
    "9": [14, 17, 17, 15, 1, 2, 12],
    "A": [14, 17, 17, 31, 17, 17, 17],
    "B": [30, 17, 17, 30, 17, 17, 30],
    "C": [14, 17, 16, 16, 16, 17, 14],
    "D": [30, 17, 17, 17, 17, 17, 30],
    "E": [31, 16, 16, 30, 16, 16, 31],
    "F": [31, 16, 16, 30, 16, 16, 16],
    "G": [14, 17, 16, 23, 17, 17, 15],
    "H": [17, 17, 17, 31, 17, 17, 17],
    "I": [14, 4, 4, 4, 4, 4, 14],
    "J": [7, 2, 2, 2, 18, 18, 12],
    "K": [17, 18, 20, 24, 20, 18, 17],
    "L": [16, 16, 16, 16, 16, 16, 31],
    "M": [17, 27, 21, 21, 17, 17, 17],
    "N": [17, 25, 21, 19, 17, 17, 17],
    "O": [14, 17, 17, 17, 17, 17, 14],
    "P": [30, 17, 17, 30, 16, 16, 16],
    "Q": [14, 17, 17, 17, 21, 18, 13],
    "R": [30, 17, 17, 30, 20, 18, 17],
    "S": [15, 16, 16, 14, 1, 1, 30],
    "T": [31, 4, 4, 4, 4, 4, 4],
    "U": [17, 17, 17, 17, 17, 17, 14],
    "V": [17, 17, 17, 17, 17, 10, 4],
    "W": [17, 17, 17, 21, 21, 27, 17],
    "X": [17, 17, 10, 4, 10, 17, 17],
    "Y": [17, 17, 10, 4, 4, 4, 4],
    "Z": [31, 1, 2, 4, 8, 16, 31],
}


def _save_png_fallback(sizes, runtimes):
    """Render a crisp 900x500 RGB PNG grouped bar chart in pure Python."""
    W, H = 900, 500
    pad_l, pad_r, pad_t, pad_b = 90, 25, 55, 85
    chart_w = W - pad_l - pad_r
    chart_h = H - pad_t - pad_b

    # Flat RGB bytearray (white background)
    buf = bytearray([255] * (W * H * 3))

    def fill_rect(x0, y0, x1, y1, rgb):
        r, g, b = rgb
        x0, x1 = max(0, int(x0)), min(W, int(x1))
        y0, y1 = max(0, int(y0)), min(H, int(y1))
        row_bytes = bytes([r, g, b]) * max(0, x1 - x0)
        for y in range(y0, y1):
            idx = (y * W + x0) * 3
            buf[idx:idx + len(row_bytes)] = row_bytes

    def draw_text(x, y, text, rgb=(30, 30, 30), scale=2):
        cx = int(x)
        for ch in text.upper():
            glyph = _FONT_5X7.get(ch, _FONT_5X7[" "])
            for ry, bits in enumerate(glyph):
                for rx in range(5):
                    if bits & (1 << (4 - rx)):
                        fill_rect(cx + rx * scale, y + ry * scale,
                                  cx + (rx + 1) * scale, y + (ry + 1) * scale, rgb)
            cx += 6 * scale

    palette = [
        (76, 114, 176),
        (221, 132, 82),
        (85, 168, 104),
        (196, 78, 82),
        (129, 114, 178),
    ]

    all_vals = [v for vals in runtimes.values() for v in vals if v > 0]
    y_lo = math.floor(math.log10(min(all_vals))) - 0.2
    y_hi = math.ceil(math.log10(max(all_vals))) + 0.2

    def to_y(val):
        lv = math.log10(max(val, 1e-9))
        frac = (lv - y_lo) / (y_hi - y_lo)
        return pad_t + chart_h * (1.0 - frac)

    # Border & title
    fill_rect(0, 0, W, 2, (200, 200, 200))
    fill_rect(0, H - 2, W, H, (200, 200, 200))
    draw_text(145, 18, "ALGORITHM RUNTIME COMPARISON - MINI-COURIER PLANNER", scale=2)

    # Gridlines + Y tick labels
    for exp in range(int(math.floor(y_lo)), int(math.ceil(y_hi)) + 1):
        yv = 10 ** exp
        yp = int(to_y(yv))
        if pad_t <= yp <= pad_t + chart_h:
            fill_rect(pad_l, yp, pad_l + chart_w, yp + 1, (220, 220, 220))
            lbl = f"{yv:.3f}" if yv < 1 else f"{yv:.1f}"
            draw_text(10, yp - 5, f"{lbl} MS", scale=1)

    # Bars & X labels
    n_groups = len(sizes)
    n_bars = len(runtimes)
    group_w = chart_w / n_groups
    group_gap = 0.25
    bwf = (1.0 - group_gap) / n_bars
    bar_px_w = bwf * group_w

    for g_idx, size in enumerate(sizes):
        for b_idx, (_, times) in enumerate(runtimes.items()):
            val = times[g_idx]
            x0 = pad_l + g_idx * group_w + (group_gap / 2 + b_idx * bwf) * group_w
            y_top = to_y(val)
            fill_rect(x0, y_top, x0 + bar_px_w, pad_t + chart_h, palette[b_idx % len(palette)])
        cx = int(pad_l + (g_idx + 0.5) * group_w) - 24
        draw_text(cx, pad_t + chart_h + 12, f"N={size}", scale=2)

    # Axes
    fill_rect(pad_l, pad_t, pad_l + 2, pad_t + chart_h, (0, 0, 0))
    fill_rect(pad_l, pad_t + chart_h, pad_l + chart_w, pad_t + chart_h + 2, (0, 0, 0))

    # Legend
    lx0, ly = pad_l + 10, pad_t + chart_h + 46
    for b_idx, algo in enumerate(runtimes):
        lx = lx0 + b_idx * 160
        fill_rect(lx, ly, lx + 14, ly + 14, palette[b_idx % len(palette)])
        draw_text(lx + 20, ly + 3, algo, scale=1)

    # Encode PNG
    stride = W * 3
    raw = b"".join(b"\x00" + buf[y * stride:(y + 1) * stride] for y in range(H))

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png_bytes = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", ihdr)
        + chunk(b"IDAT", zlib.compress(raw, level=6))
        + chunk(b"IEND", b"")
    )
    with open("runtime_chart.png", "wb") as f:
        f.write(png_bytes)
    print("  [CHART] PNG chart saved -> runtime_chart.png (pure-Python fallback)")


if __name__ == "__main__":
    run_phase4()
