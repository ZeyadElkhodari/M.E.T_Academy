import heapq

grid = ["....", ".##.", "...#", "...."]
start, target = (0, 0), (3, 3)
h = lambda p: abs(p[0] - target[0]) + abs(p[1] - target[1])
queue, distance, previous = [(h(start), 0, start)], {start: 0}, {}

while queue:
    _, cost, cell = heapq.heappop(queue)
    if cell == target:
        break
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        nxt = cell[0] + dr, cell[1] + dc
        r, c = nxt
        new = cost + 1
        if 0 <= r < 4 and 0 <= c < 4 and grid[r][c] != "#" and new < distance.get(nxt, float("inf")):
            distance[nxt], previous[nxt] = new, cell
            heapq.heappush(queue, (new + h(nxt), new, nxt))

path, cell = [], target
while cell != start and cell in previous:
    path.append(cell)
    cell = previous[cell]
print("Path:", [start] + path[::-1] if cell == start else "Not found")
