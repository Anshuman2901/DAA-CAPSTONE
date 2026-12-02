"""
phase2_sorting_knapsack.py - Phase 2: Package Prioritization & Box Filling
=========================================================================
1. Merge Sort     - sort parcels by (priority ASC, deadline ASC, value DESC)
2. Quick Sort     - alternative sort for verification & performance comparison
3. 0-1 Knapsack DP - select the optimal subset within van weight capacity
"""

from data import PARCELS_SMALL, CAPACITY_KG, GRAPH_NODES


# ---------------------------------------------------------------------------
# SORTING ALGORITHMS
# ---------------------------------------------------------------------------

def sort_key(parcel):
    """
    Composite sort key:
        1. priority   (1 = highest, ascending)
        2. deadline   (earlier deadline first, ascending)
        3. value      (higher value first, descending -> negate)
    """
    return (parcel["priority"], parcel["deadline"], -parcel["value"])


def merge_sort(parcels):
    """
    Merge Sort - O(n log n) worst-case, stable sort.
    Splits the list recursively and merges sub-lists in sorted order.
    """
    if len(parcels) <= 1:
        return parcels[:]

    mid = len(parcels) // 2
    left = merge_sort(parcels[:mid])
    right = merge_sort(parcels[mid:])
    return _merge(left, right)


def _merge(left, right):
    """Merge two sorted sub-lists into one sorted list."""
    result, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if sort_key(left[i]) <= sort_key(right[j]):
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1
    result.extend(left[i:])
    result.extend(right[j:])
    return result


def quick_sort(parcels):
    """
    Quick Sort - O(n log n) average, O(n^2) worst case, in-place.
    Uses the middle element as pivot to reduce worst-case probability on
    already-sorted or reverse-sorted inputs.
    """
    copied = list(parcels)
    if len(copied) > 1:
        _quick_sort_inplace(copied, 0, len(copied) - 1)
    return copied


def _quick_sort_inplace(arr, low, high):
    """Recursive in-place Quick Sort."""
    if low < high:
        pi = _partition(arr, low, high)
        _quick_sort_inplace(arr, low, pi - 1)
        _quick_sort_inplace(arr, pi + 1, high)


def _partition(arr, low, high):
    """Lomuto partition scheme with middle-element pivot."""
    mid = (low + high) // 2
    arr[mid], arr[high] = arr[high], arr[mid]
    pivot = sort_key(arr[high])
    i = low - 1
    for j in range(low, high):
        if sort_key(arr[j]) <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


# ---------------------------------------------------------------------------
# 0-1 KNAPSACK (Dynamic Programming)
# ---------------------------------------------------------------------------

def knapsack_dp_table(parcels, capacity):
    """
    Build the full 2-D DP table for 0-1 Knapsack and backtrack selection.

    Tie-breaking note:
        Parcels are expected to be pre-sorted by priority/deadline. During
        backtracking, `dp[i][w] != dp[i - 1][w]` skips item `i` when an
        equal value is achievable using earlier (higher-priority) items.
    """
    if capacity <= 0 or not parcels:
        return 0, [], [[0] * (max(capacity, 0) + 1)]

    n = len(parcels)
    dp = [[0] * (capacity + 1) for _ in range(n + 1)]

    for i in range(1, n + 1):
        w_i = parcels[i - 1]["weight"]
        v_i = parcels[i - 1]["value"]
        for w in range(capacity + 1):
            dp[i][w] = dp[i - 1][w]
            if w_i <= w:
                dp[i][w] = max(dp[i][w], dp[i - 1][w - w_i] + v_i)

    selected = []
    w = capacity
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i - 1][w]:
            selected.append(parcels[i - 1])
            w -= parcels[i - 1]["weight"]

    return dp[n][capacity], list(reversed(selected)), dp


def knapsack_dp(parcels, capacity):
    """
    0-1 Knapsack using a 2-D DP table.

    Returns
    -------
    max_value     : int   - maximum value achievable
    selected      : list  - subset of parcel dicts chosen
    dp_table_last : list  - last row of the DP table (for evidence)
    """
    max_val, selected, dp = knapsack_dp_table(parcels, capacity)
    return max_val, selected, dp[-1]


# ---------------------------------------------------------------------------
# DISPLAY HELPERS
# ---------------------------------------------------------------------------

def print_parcel_table(parcels, title="Parcels"):
    print(f"\n  {title}")
    print(f"  {'ID':<6} {'Weight':<8} {'Value':<8} {'Deadline':<10} {'Prio':<6} {'Destination'}")
    print("  " + "-" * 58)
    for p in parcels:
        dest_id = p.get("destination")
        dest_lbl = f"{dest_id} ({GRAPH_NODES[dest_id]})" if dest_id in GRAPH_NODES else "-"
        print(f"  {p['id']:<6} {p['weight']:<8} {p['value']:<8} "
              f"{p['deadline']:<10} {p['priority']:<6} {dest_lbl}")


def print_dp_table(dp, parcels, capacity):
    """Print full 2-D DP table for small datasets."""
    print(f"\n  Full 2-D DP Table (rows = items 0..{len(parcels)}, cols = w 0..{capacity}):")
    header = "  Item\\w | " + " ".join(f"{w:3}" for w in range(capacity + 1))
    print(header)
    print("  " + "-" * (len(header) - 2))
    for i, row in enumerate(dp):
        lbl = "0(none)" if i == 0 else f"{i}({parcels[i - 1]['id']})"
        vals = " ".join(f"{v:3}" for v in row)
        print(f"  {lbl:<7}| {vals}")


def run_phase2(parcels=None, capacity=None, label="Small Dataset"):
    if parcels is None:
        parcels = PARCELS_SMALL
    if capacity is None:
        capacity = CAPACITY_KG

    print("=" * 65)
    print("  PHASE 2 - PACKAGE PRIORITIZATION & BOX FILLING")
    print(f"  Dataset: {label}  |  Parcels: {len(parcels)}  |  Capacity: {capacity} kg")
    print("=" * 65)

    # -- Step 1: Sort with Merge Sort (primary) ---------------------
    sorted_merge = merge_sort(parcels)
    print_parcel_table(sorted_merge, "Sorted Parcels (Merge Sort - Primary)")

    # -- Step 2: Sort with Quick Sort (cross-check) -----------------
    sorted_quick = quick_sort(parcels)
    if len(parcels) <= 12:
        print_parcel_table(sorted_quick, "Sorted Parcels (Quick Sort - Verification)")
    orders_match = [p["id"] for p in sorted_merge] == [p["id"] for p in sorted_quick]
    print(f"\n  Sorting consistency check (Merge Sort == Quick Sort): {orders_match}")

    # -- Step 3: 0-1 Knapsack DP ------------------------------------
    max_val, selected, dp = knapsack_dp_table(sorted_merge, capacity)
    total_wt = sum(p["weight"] for p in selected)
    utilization = (total_wt / capacity * 100.0) if capacity > 0 else 0.0

    print(f"\n  [KNAPSACK DP RESULT] (capacity = {capacity} kg)")
    print(f"  Maximum value achievable : {max_val} pts")
    print(f"  Total weight packed      : {total_wt} / {capacity} kg ({utilization:.1f}% utilized)")
    print_parcel_table(selected, "Selected Parcels (Optimal Packing Plan)")

    if len(parcels) <= 12 and capacity <= 20:
        print_dp_table(dp, sorted_merge, capacity)
    else:
        print(f"\n  DP Table - last row (dp[{len(parcels)}][0..{capacity}]):")
        print("  w  : " + "  ".join(f"{w:3}" for w in range(capacity + 1)))
        print("  val: " + "  ".join(f"{v:3}" for v in dp[-1]))

    print("\n[OK] Phase 2 complete.\n")
    return sorted_merge, selected


if __name__ == "__main__":
    run_phase2()
