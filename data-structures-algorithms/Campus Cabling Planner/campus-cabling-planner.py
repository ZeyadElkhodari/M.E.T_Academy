edges = [(3, "Library", "Lab"), (4, "Library", "Hall"),
         (2, "Lab", "Hall"), (5, "Lab", "Office"),
         (6, "Hall", "Dorm"), (3, "Office", "Dorm")]
parent = {v: v for _, a, b in edges for v in (a, b)}

def find(v):
    if parent[v] != v:
        parent[v] = find(parent[v])
    return parent[v]

chosen, total = [], 0
for cost, a, b in sorted(edges):
    x, y = find(a), find(b)
    if x != y:
        parent[x] = y
        chosen.append((a, b, cost))
        total += cost

print("Connections:", chosen)
print("Total:", total)
