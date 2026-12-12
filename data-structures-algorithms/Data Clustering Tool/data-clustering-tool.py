from itertools import combinations
from math import dist

points = {"A": (1, 1), "B": (1, 2), "C": (8, 8), "D": (9, 8), "E": (8, 9)}
k = 2
parent = {p: p for p in points}

def find(p):
    if parent[p] != p:
        parent[p] = find(parent[p])
    return parent[p]

groups = len(points)
edges = sorted((dist(points[a], points[b]), a, b) for a, b in combinations(points, 2))
for _, a, b in edges:
    x, y = find(a), find(b)
    if x != y and groups > k:
        parent[x] = y
        groups -= 1

clusters = {}
for point in points:
    clusters.setdefault(find(point), []).append(point)
print("Clusters:", list(clusters.values()))
