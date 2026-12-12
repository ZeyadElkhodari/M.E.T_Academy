import heapq

metro = {"Helwan": [("Maadi", 8)], "Maadi": [("Helwan", 8), ("Sadat", 12), ("Tora", 5)],
         "Tora": [("Maadi", 5), ("Sadat", 10)], "Sadat": [("Maadi", 12), ("Tora", 10), ("Attaba", 4)],
         "Attaba": [("Sadat", 4)]}
start, target = "Helwan", "Attaba"
distance, previous = {start: 0}, {}
queue = [(0, start)]

while queue:
    cost, station = heapq.heappop(queue)
    if cost != distance[station]:
        continue
    for nxt, minutes in metro[station]:
        new = cost + minutes
        if new < distance.get(nxt, float("inf")):
            distance[nxt], previous[nxt] = new, station
            heapq.heappush(queue, (new, nxt))

path, station = [], target
while station != start and station in previous:
    path.append(station)
    station = previous[station]
print("Route:", [start] + path[::-1] if station == start else "Not found")
print("Time:", distance.get(target, "N/A"), "minutes")
