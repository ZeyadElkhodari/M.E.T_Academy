grid = ["11000", "11000", "00100", "00011"]
seen, sizes = set(), []

for r in range(len(grid)):
    for c in range(len(grid[0])):
        if grid[r][c] == "1" and (r, c) not in seen:
            stack, size = [(r, c)], 0
            seen.add((r, c))
            while stack:
                x, y = stack.pop()
                size += 1
                for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
                    p = x + dx, y + dy
                    a, b = p
                    if 0 <= a < len(grid) and 0 <= b < len(grid[0]) and grid[a][b] == "1" and p not in seen:
                        seen.add(p)
                        stack.append(p)
            sizes.append(size)

print("Islands:", len(sizes), "Sizes:", sizes)
