"""Deterministic multi-route maze generators for three distinct playable maps."""
import random

MAP_NAMES = [
    'Map 1: Classic',
    'Map 2: Hub & Loops',
    'Map 3: Chambers',
]


def _ensure_odd_dims(rows, cols):
    return rows + (rows % 2 == 0), cols + (cols % 2 == 0)


def _braid_dead_ends(grid, rng, braid_ratio):
    rows, cols = len(grid), len(grid[0])
    odd_cells = [(r, c) for r in range(1, rows - 1, 2) for c in range(1, cols - 1, 2)]
    rng.shuffle(odd_cells)
    for r, c in odd_cells:
        open_neighbors = 0
        closed_links = []
        for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            nr, nc = r + dr, c + dc
            wr, wc = r + dr // 2, c + dc // 2
            if 1 <= nr < rows - 1 and 1 <= nc < cols - 1:
                if grid[wr][wc] == 0:
                    open_neighbors += 1
                elif grid[nr][nc] == 0:
                    closed_links.append((wr, wc))
        if open_neighbors == 1 and closed_links and rng.random() < braid_ratio:
            wr, wc = rng.choice(closed_links)
            grid[wr][wc] = 0


def build_maze(rows=19, cols=25, seed=12, braid_ratio=0.55):
    """Map 1: Deterministic DFS winding maze with braided alternative detours."""
    rows, cols = _ensure_odd_dims(rows, cols)
    grid = [[1 for _ in range(cols)] for _ in range(rows)]
    rng = random.Random(seed)
    start = (rows - 2, 1)
    goal = (1, cols - 2)

    stack = [start]
    grid[start[0]][start[1]] = 0
    while stack:
        r, c = stack[-1]
        options = []
        for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            nr, nc = r + dr, c + dc
            if 1 <= nr < rows - 1 and 1 <= nc < cols - 1 and grid[nr][nc] == 1:
                options.append((nr, nc, dr, dc))
        if options:
            nr, nc, dr, dc = rng.choice(options)
            grid[r + dr // 2][c + dc // 2] = 0
            grid[nr][nc] = 0
            stack.append((nr, nc))
        else:
            stack.pop()

    if braid_ratio > 0.0:
        _braid_dead_ends(grid, rng, braid_ratio)

    grid[start[0]][start[1]] = 0
    grid[goal[0]][goal[1]] = 0
    return grid, start, goal


def build_hub_loops_maze(rows=19, cols=25, seed=204):
    """Map 2: Prim-style branching maze with structured central loop rings (top-left to bottom-right)."""
    rows, cols = _ensure_odd_dims(rows, cols)
    grid = [[1 for _ in range(cols)] for _ in range(rows)]
    rng = random.Random(seed)
    start = (1, 1)
    goal = (rows - 2, cols - 2)

    # Randomized Prim's spanning tree produces dense short junctions
    in_tree = {start}
    grid[start[0]][start[1]] = 0
    frontier = []

    def add_frontier(r, c):
        for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            nr, nc = r + dr, c + dc
            if 1 <= nr < rows - 1 and 1 <= nc < cols - 1 and (nr, nc) not in in_tree:
                frontier.append((r, c, nr, nc))

    add_frontier(*start)
    while frontier:
        idx = rng.randrange(len(frontier))
        r, c, nr, nc = frontier.pop(idx)
        if (nr, nc) in in_tree:
            continue
        in_tree.add((nr, nc))
        grid[(r + nr) // 2][(c + nc) // 2] = 0
        grid[nr][nc] = 0
        add_frontier(nr, nc)

    # Carve architectural concentric loop corridors on odd grid lines around center
    r_mid = (rows // 2) | 1
    c_mid = (cols // 2) | 1
    for dr_span, dc_span in ((4, 6), (2, 2)):
        r_lo, r_hi = max(1, r_mid - dr_span), min(rows - 2, r_mid + dr_span)
        c_lo, c_hi = max(1, c_mid - dc_span), min(cols - 2, c_mid + dc_span)
        for c in range(c_lo, c_hi + 1):
            grid[r_lo][c] = 0
            grid[r_hi][c] = 0
        for r in range(r_lo, r_hi + 1):
            grid[r][c_lo] = 0
            grid[r][c_hi] = 0

    # Four cardinal spokes connecting outer ring to inner ring
    for c in range(c_mid - 2, c_mid + 3):
        grid[r_mid][c] = 0
    for r in range(r_mid - 4, r_mid + 5):
        grid[r][c_mid] = 0

    _braid_dead_ends(grid, rng, 0.38)
    grid[start[0]][start[1]] = 0
    grid[goal[0]][goal[1]] = 0
    return grid, start, goal


def build_chambers_maze(rows=21, cols=27, seed=909):
    """Map 3: Larger 21x27 momentum-carved wing maze (bottom-center to top-center)."""
    rows, cols = _ensure_odd_dims(rows, cols)
    grid = [[1 for _ in range(cols)] for _ in range(rows)]
    rng = random.Random(seed)
    c_mid = (cols // 2) | 1
    start = (rows - 2, c_mid)
    goal = (1, c_mid)

    stack = [(start[0], start[1], None)]
    grid[start[0]][start[1]] = 0
    while stack:
        r, c, last_dir = stack[-1]
        options = []
        for dr, dc in ((-2, 0), (2, 0), (0, -2), (0, 2)):
            nr, nc = r + dr, c + dc
            if 1 <= nr < rows - 1 and 1 <= nc < cols - 1 and grid[nr][nc] == 1:
                options.append((nr, nc, dr, dc))
        if options:
            # 72% momentum bias creates longer straight galleries and wing corridors
            same = [o for o in options if (o[2], o[3]) == last_dir]
            if same and rng.random() < 0.72:
                nr, nc, dr, dc = same[0]
            else:
                nr, nc, dr, dc = rng.choice(options)
            grid[r + dr // 2][c + dc // 2] = 0
            grid[nr][nc] = 0
            stack.append((nr, nc, (dr, dc)))
        else:
            stack.pop()

    # Open flanking cross-corridors across upper and lower wings for multi-route replanning
    _braid_dead_ends(grid, rng, 0.65)
    for wing_r in (3, rows - 4):
        for c in range(3, cols - 3, 2):
            if grid[wing_r][c - 1] == 1 and rng.random() < 0.45:
                grid[wing_r][c - 1] = 0

    grid[start[0]][start[1]] = 0
    grid[goal[0]][goal[1]] = 0
    return grid, start, goal


def build_named_map(map_name):
    """Return (grid, start, goal) for one of the three playable maps."""
    if map_name == MAP_NAMES[0]:
        return build_maze(19, 25, seed=12, braid_ratio=0.55)
    if map_name == MAP_NAMES[1]:
        return build_hub_loops_maze(19, 25, seed=204)
    if map_name == MAP_NAMES[2]:
        return build_chambers_maze(21, 27, seed=909)
    raise ValueError(f'Unknown maze map: {map_name}')


def count_open_cells(grid):
    """Return total traversable corridor cells in the maze."""
    return sum(1 for row in grid for cell in row if cell == 0)
