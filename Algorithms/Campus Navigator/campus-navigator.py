import heapq

graph = {"Gate": [("Library", 4), ("Lab", 2)], "Library": [("Hall", 3)],
         "Lab": [("Library", 1), ("Hall", 7)], "Hall": []}
start, target = "Gate", "Hall"
distance, previous = {start: 0}, {}
queue = [(0, start)]

while queue:
    cost, node = heapq.heappop(queue)
    if cost != distance[node]:
        continue
    for nxt, weight in graph[node]:
        new = cost + weight
        if new < distance.get(nxt, float("inf")):
            distance[nxt], previous[nxt] = new, node
            heapq.heappush(queue, (new, nxt))

path, node = [], target
while node != start and node in previous:
    path.append(node)
    node = previous[node]
print("Route:", [start] + path[::-1] if node == start else "Not found")
print("Distance:", distance.get(target, "N/A"))
