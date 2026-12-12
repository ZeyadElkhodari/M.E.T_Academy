import heapq

graph = {"R1": [("R2", 4), ("R3", 2)], "R2": [("R1", 4), ("R3", 1), ("R4", 5)],
         "R3": [("R1", 2), ("R2", 1), ("R4", 8)], "R4": [("R2", 5), ("R3", 8)]}

for start in graph:
    distance, queue = {start: 0}, [(0, start)]
    while queue:
        cost, node = heapq.heappop(queue)
        if cost != distance[node]:
            continue
        for nxt, weight in graph[node]:
            new = cost + weight
            if new < distance.get(nxt, float("inf")):
                distance[nxt] = new
                heapq.heappush(queue, (new, nxt))
    print(start, distance)
