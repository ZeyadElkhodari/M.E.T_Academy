edges = [(4, "Cairo", "Giza"), (7, "Cairo", "Tanta"),
         (3, "Giza", "Tanta"), (5, "Tanta", "Mansoura"),
         (8, "Alexandria", "Tanta"), (9, "Giza", "Alexandria")]
parent = {v: v for _, a, b in edges for v in (a, b)}

def find(v):
    if parent[v] != v:
        parent[v] = find(parent[v])
    return parent[v]

roads, total = [], 0
for cost, a, b in sorted(edges):
    x, y = find(a), find(b)
    if x != y:
        parent[x] = y
        roads.append((a, b, cost))
        total += cost

print("Roads:", roads)
print("Total:", total)
