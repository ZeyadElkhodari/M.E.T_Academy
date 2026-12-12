import heapq

graph = {"A": [(4, "B"), (2, "C")], "B": [(4, "A"), (1, "C"), (5, "D")],
         "C": [(2, "A"), (1, "B"), (8, "D")], "D": [(5, "B"), (8, "C")]}
queue, seen, chosen, total = [(0, "A", None)], set(), [], 0

while queue:
    cost, node, parent = heapq.heappop(queue)
    if node in seen:
        continue
    seen.add(node)
    if parent is not None:
        chosen.append((parent, node, cost))
        total += cost
    for weight, nxt in graph[node]:
        if nxt not in seen:
            heapq.heappush(queue, (weight, nxt, node))

print("Connections:", chosen)
print("Total:", total)
