import heapq

roads = {"Hospital": [("Square", 3), ("Bridge", 6)], "Square": [("Market", 4)],
         "Bridge": [("Market", 2), ("School", 5)], "Market": [("School", 3)], "School": []}
start, target = "Hospital", "School"
distance, previous = {start: 0}, {}
queue = [(0, start)]

while queue:
    cost, node = heapq.heappop(queue)
    if cost != distance[node]:
        continue
    for nxt, minutes in roads[node]:
        new = cost + minutes
        if new < distance.get(nxt, float("inf")):
            distance[nxt], previous[nxt] = new, node
            heapq.heappush(queue, (new, nxt))

path, node = [], target
while node != start and node in previous:
    path.append(node)
    node = previous[node]
print("Route:", [start] + path[::-1] if node == start else "Not found")
print("Time:", distance.get(target, "N/A"), "minutes")
