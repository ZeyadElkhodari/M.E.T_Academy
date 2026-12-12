import heapq

roads = {"Depot": [("A", 4), ("B", 2)], "A": [("C", 3)],
         "B": [("A", 1), ("C", 6)], "C": []}
start = "Depot"
distance, previous = {start: 0}, {}
queue = [(0, start)]

while queue:
    cost, node = heapq.heappop(queue)
    if cost != distance[node]:
        continue
    for nxt, weight in roads[node]:
        new = cost + weight
        if new < distance.get(nxt, float("inf")):
            distance[nxt], previous[nxt] = new, node
            heapq.heappush(queue, (new, nxt))

for target in distance:
    path, node = [], target
    while node != start:
        path.append(node)
        node = previous[node]
    print(target, [start] + path[::-1], distance[target])
