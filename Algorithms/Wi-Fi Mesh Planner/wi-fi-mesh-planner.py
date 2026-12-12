edges = [(8, "AP1", "AP2"), (4, "AP1", "AP3"), (2, "AP2", "AP3"),
         (7, "AP2", "AP4"), (5, "AP3", "AP4"), (3, "AP4", "AP5")]
parent = {v: v for _, a, b in edges for v in (a, b)}

def find(v):
    if parent[v] != v:
        parent[v] = find(parent[v])
    return parent[v]

links, total = [], 0
for cost, a, b in sorted(edges):
    x, y = find(a), find(b)
    if x != y:
        parent[x] = y
        links.append((a, b, cost))
        total += cost

print("Links:", links)
print("Total:", total)
