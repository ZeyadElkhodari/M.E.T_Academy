from collections import deque

maze = ["S...#", ".#...", "...#.", "#....", "....E"]
queue, previous = deque([(0, 0)]), {(0, 0): None}

while queue:
    r, c = queue.popleft()
    if (r, c) == (4, 4):
        break
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        cell = r + dr, c + dc
        x, y = cell
        if 0 <= x < 5 and 0 <= y < 5 and maze[x][y] != "#" and cell not in previous:
            previous[cell] = (r, c)
            queue.append(cell)

path, cell = [], (4, 4)
while cell in previous:
    path.append(cell)
    cell = previous[cell]
print("Path:", path[::-1] if path and path[-1] == (0, 0) else "Not found")
