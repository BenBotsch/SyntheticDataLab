"""Reference example of the guide for partitions, parents and categories.

The parent check applies to direct transformations. Purely generative methods
record the observed fit dataset instead.
"""

from collections import Counter
from itertools import combinations


def check_split(parts, parent_groups):
    """Raise ValueError when partitions overlap or a parent is not in train."""
    if set(parts) != {"train", "dev", "test"} or not all(parts.values()):
        raise ValueError("missing partition")
    for a, b in combinations(parts, 2):
        if set(parts[a]) & set(parts[b]):
            raise ValueError("group leakage")
    for parents in parent_groups:
        if not parents or not set(parents) <= set(parts["train"]):
            raise ValueError("invalid parents")


def tv(a, b):
    """Return the total variation distance between two samples of categories."""
    x, y = Counter(a), Counter(b)
    if not x or not y:
        raise ValueError("empty")
    return sum(abs(x[v] / x.total() - y[v] / y.total()) for v in x.keys() | y.keys()) / 2
