"""
Sorting and searching algorithms written as *generators*.

Each algorithm works on the list in place and uses `yield` to report a
small dictionary (a "step") every time something interesting happens,
like comparing two items or swapping them. The GUI asks for one step at
a time and redraws the bars, so this file does not need to know
anything about Tkinter.

A step looks like:
    {"kind": "compare", "indices": (3, 4), "line": 2, "msg": "Compare 7 and 2"}

kind    -> what happened (compare, swap, write, sorted, pivot, ...)
indices -> which positions in the list are involved
line    -> which line of the pseudocode to highlight
msg     -> a short explanation shown to the user
"""


def step(kind, indices=(), line=0, msg=""):
    """Small helper so every step has the same shape."""
    return {"kind": kind, "indices": tuple(indices), "line": line, "msg": msg}


# ----------------------------------------------------------------------
# Sorting algorithms
# ----------------------------------------------------------------------

def bubble_sort(a):
    n = len(a)
    for i in range(n - 1):
        swapped = False
        for j in range(n - 1 - i):
            yield step("compare", (j, j + 1), 2, f"Compare {a[j]} and {a[j + 1]}")
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
                yield step("swap", (j, j + 1), 3,
                           f"{a[j + 1]} is bigger than {a[j]}, so swap them")
        yield step("sorted", (n - 1 - i,), 4,
                   f"{a[n - 1 - i]} has bubbled up to its final place")
        if not swapped:
            yield step("done", (), 5, "No swaps in this pass, so the list is already sorted!")
            return
    yield step("done", (), 5, "Sorted!")


def insertion_sort(a):
    n = len(a)
    for i in range(1, n):
        yield step("pick", (i,), 1, f"Pick {a[i]} and insert it into the sorted part on the left")
        j = i
        while j > 0:
            yield step("compare", (j - 1, j), 2, f"Is {a[j - 1]} bigger than {a[j]}?")
            if a[j - 1] > a[j]:
                a[j - 1], a[j] = a[j], a[j - 1]
                yield step("swap", (j - 1, j), 3, f"Yes, move {a[j - 1]} one step left")
                j -= 1
            else:
                break
        yield step("info", (), 4, f"The first {i + 1} items are now in order")
    yield step("done", (), 4, "Sorted!")


def selection_sort(a):
    n = len(a)
    for i in range(n - 1):
        smallest = i
        yield step("newmin", (i,), 1, f"Assume {a[i]} is the smallest for now")
        for j in range(i + 1, n):
            yield step("compare", (smallest, j), 2, f"Compare {a[j]} with the current smallest {a[smallest]}")
            if a[j] < a[smallest]:
                smallest = j
                yield step("newmin", (j,), 3, f"{a[j]} is the new smallest")
        if smallest != i:
            a[i], a[smallest] = a[smallest], a[i]
            yield step("swap", (i, smallest), 4, f"Swap the smallest ({a[i]}) into position {i}")
        yield step("sorted", (i,), 5, f"{a[i]} is in its final place")
    if n > 0:
        yield step("sorted", (n - 1,), 5, "The last item is automatically in place")
    yield step("done", (), 5, "Sorted!")


def merge_sort(a):
    yield from _merge_sort(a, 0, len(a) - 1)
    yield step("done", (), 5, "Sorted!")


def _merge_sort(a, lo, hi):
    if lo >= hi:
        return
    mid = (lo + hi) // 2
    yield step("range", (lo, hi), 0, f"Split positions {lo}-{hi} into two halves")
    yield from _merge_sort(a, lo, mid)
    yield from _merge_sort(a, mid + 1, hi)

    yield step("range", (lo, hi), 3, f"Merge the two sorted halves of positions {lo}-{hi}")
    left = a[lo:mid + 1]
    right = a[mid + 1:hi + 1]
    i = j = 0
    k = lo
    while i < len(left) and j < len(right):
        yield step("compare", (k, mid + 1 + j), 3, f"Compare {left[i]} (left half) and {right[j]} (right half)")
        if left[i] <= right[j]:
            a[k] = left[i]
            i += 1
        else:
            a[k] = right[j]
            j += 1
        yield step("write", (k,), 4, f"Write {a[k]} into position {k}")
        k += 1
    # copy whatever is left over
    while i < len(left):
        a[k] = left[i]
        yield step("write", (k,), 4, f"Copy leftover {a[k]} into position {k}")
        i += 1
        k += 1
    while j < len(right):
        a[k] = right[j]
        yield step("write", (k,), 4, f"Copy leftover {a[k]} into position {k}")
        j += 1
        k += 1


def quick_sort(a):
    yield from _quick_sort(a, 0, len(a) - 1)
    yield step("done", (), 5, "Sorted!")


def _quick_sort(a, lo, hi):
    if lo > hi:
        return
    if lo == hi:
        yield step("sorted", (lo,), 5, f"{a[lo]} is alone, so it is in its final place")
        return
    pivot = a[hi]
    yield step("pivot", (hi,), 0, f"Choose {pivot} (the last item) as the pivot")
    i = lo
    for j in range(lo, hi):
        yield step("compare", (j, hi), 2, f"Is {a[j]} smaller than the pivot {pivot}?")
        if a[j] < pivot:
            if i != j:
                a[i], a[j] = a[j], a[i]
                yield step("swap", (i, j), 3, f"Yes, move {a[i]} to the left side")
            i += 1
    if i != hi:
        a[i], a[hi] = a[hi], a[i]
        yield step("swap", (i, hi), 4, f"Put the pivot {pivot} between the two sides")
    yield step("sorted", (i,), 4, f"Pivot {pivot} is now in its final place")
    yield from _quick_sort(a, lo, i - 1)
    yield from _quick_sort(a, i + 1, hi)


# ----------------------------------------------------------------------
# Searching algorithms
# ----------------------------------------------------------------------

def linear_search(a, target):
    for i in range(len(a)):
        yield step("check", (i,), 1, f"Check position {i}: is {a[i]} equal to {target}?")
        if a[i] == target:
            yield step("found", (i,), 2, f"Found {target} at position {i}!")
            return
    yield step("notfound", (), 3, f"{target} is not in the list")


def binary_search(a, target):
    low, high = 0, len(a) - 1
    yield step("range", (low, high), 0, "Start with the whole list")
    while low <= high:
        mid = (low + high) // 2
        yield step("check", (mid,), 2, f"Middle of {low}-{high} is position {mid}, value {a[mid]}")
        if a[mid] == target:
            yield step("found", (mid,), 3, f"Found {target} at position {mid}!")
            return
        if a[mid] < target:
            low = mid + 1
            yield step("range", (low, high), 4, f"{a[mid]} < {target}, so throw away the left half")
        else:
            high = mid - 1
            yield step("range", (low, high), 5, f"{a[mid]} > {target}, so throw away the right half")
    yield step("notfound", (), 6, f"{target} is not in the list")


# ----------------------------------------------------------------------
# Information about each algorithm (used by the GUI)
# ----------------------------------------------------------------------

ALGORITHMS = {
    "Bubble Sort": {
        "type": "sort",
        "func": bubble_sort,
        "big_o": ("O(n)", "O(n²)", "O(n²)"),
        "about": "Repeatedly walks through the list and swaps neighbours that are in the "
                 "wrong order. Big values 'bubble' to the end.",
        "code": [
            "for i from 0 to n-2:",
            "  for j from 0 to n-2-i:",
            "    compare a[j] and a[j+1]",
            "    if a[j] > a[j+1]: swap them",
            "  a[n-1-i] is in its final place",
            "stop early if a pass had no swaps",
        ],
    },
    "Insertion Sort": {
        "type": "sort",
        "func": insertion_sort,
        "big_o": ("O(n)", "O(n²)", "O(n²)"),
        "about": "Builds a sorted part on the left, one item at a time, like sorting "
                 "playing cards in your hand.",
        "code": [
            "for i from 1 to n-1:",
            "  pick a[i]",
            "  while the item on its left is bigger:",
            "    swap it one step left",
            "  the first i+1 items are sorted",
        ],
    },
    "Selection Sort": {
        "type": "sort",
        "func": selection_sort,
        "big_o": ("O(n²)", "O(n²)", "O(n²)"),
        "about": "Finds the smallest item in the unsorted part and moves it to the front. "
                 "Always does the same number of comparisons.",
        "code": [
            "for i from 0 to n-2:",
            "  smallest = i",
            "  for j from i+1 to n-1: compare a[j], a[smallest]",
            "    if a[j] < a[smallest]: smallest = j",
            "  swap a[i] and a[smallest]",
            "  a[i] is in its final place",
        ],
    },
    "Merge Sort": {
        "type": "sort",
        "func": merge_sort,
        "big_o": ("O(n log n)", "O(n log n)", "O(n log n)"),
        "about": "Divide and conquer: split the list in half, sort each half "
                 "(recursively), then merge the two sorted halves.",
        "code": [
            "split the list into two halves",
            "merge sort the left half",
            "merge sort the right half",
            "compare the front items of both halves",
            "write the smaller one back into the list",
            "done",
        ],
    },
    "Quick Sort": {
        "type": "sort",
        "func": quick_sort,
        "big_o": ("O(n log n)", "O(n log n)", "O(n²)"),
        "about": "Picks a pivot, moves smaller items to its left and bigger items to its "
                 "right, then does the same thing to each side.",
        "code": [
            "pivot = last item in the range",
            "for each other item in the range:",
            "  compare it with the pivot",
            "  if smaller: swap it to the left side",
            "put the pivot between the two sides",
            "quick sort the left side and the right side",
        ],
    },
    "Linear Search": {
        "type": "search",
        "func": linear_search,
        "big_o": ("O(1)", "O(n)", "O(n)"),
        "about": "Checks every item from left to right until it finds the target. "
                 "Works on any list, sorted or not.",
        "code": [
            "for each position i:",
            "  check a[i]",
            "  if a[i] == target: found!",
            "target is not in the list",
        ],
    },
    "Binary Search": {
        "type": "search",
        "func": binary_search,
        "big_o": ("O(1)", "O(log n)", "O(log n)"),
        "about": "Only works on a SORTED list. Looks at the middle item and throws away "
                 "the half that can't contain the target.",
        "code": [
            "low = 0, high = n-1",
            "while low <= high:",
            "  mid = (low + high) // 2",
            "  if a[mid] == target: found!",
            "  if a[mid] < target: low = mid + 1",
            "  else: high = mid - 1",
            "target is not in the list",
        ],
    },
}

SORTING = [name for name, info in ALGORITHMS.items() if info["type"] == "sort"]
SEARCHING = [name for name, info in ALGORITHMS.items() if info["type"] == "search"]


def run_to_end(func, data, *args):
    """Run an algorithm without animation and count what it did.
    Used by the 'Compare All' window."""
    stats = {"comparisons": 0, "swaps": 0, "steps": 0}
    for s in func(data, *args):
        stats["steps"] += 1
        if s["kind"] in ("compare", "check"):
            stats["comparisons"] += 1
        elif s["kind"] in ("swap", "write"):
            stats["swaps"] += 1
    return stats
