"""Grid path-planning algorithms with exploration tracing for 3D visualization."""
from collections import deque
from heapq import heappop, heappush
from itertools import count


def neighbors(grid, node, blocked):
    """Yield valid 4-connected traversable neighbor cells."""
    rows, cols = len(grid), len(grid[0])
    r, c = node
    for rr, cc in ((r - 1, c), (r + 1, c), (r, c - 1), (r, c + 1)):
        if 0 <= rr < rows and 0 <= cc < cols and grid[rr][cc] == 0 and (rr, cc) not in blocked:
            yield (rr, cc)


def reconstruct(came, goal):
    """Reconstruct path from start to goal using predecessor map."""
    if goal not in came:
        return []
    path = [goal]
    while path[-1] in came and came[path[-1]] is not None:
        path.append(came[path[-1]])
    return path[::-1]


def _is_valid_cell(grid, cell, blocked):
    rows, cols = len(grid), len(grid[0])
    r, c = cell
    return 0 <= r < rows and 0 <= c < cols and grid[r][c] == 0 and cell not in blocked


def _astar_trace(grid, start, goal, blocked=None):
    blocked = set(blocked) if blocked else set()
    if not _is_valid_cell(grid, start, blocked) or not _is_valid_cell(grid, goal, blocked):
        return [], 0, []

    seq = count()
    h0 = abs(start[0] - goal[0]) + abs(start[1] - goal[1])
    frontier = [(h0, h0, next(seq), start)]
    came = {start: None}
    cost = {start: 0}
    closed = set()
    explored_order = []

    while frontier:
        _, _, _, cur = heappop(frontier)
        if cur in closed:
            continue
        closed.add(cur)
        explored_order.append(cur)
        if cur == goal:
            return reconstruct(came, goal), len(explored_order), explored_order
        for nxt in neighbors(grid, cur, blocked):
            if nxt in closed:
                continue
            new_cost = cost[cur] + 1
            if nxt not in cost or new_cost < cost[nxt]:
                cost[nxt] = new_cost
                h = abs(nxt[0] - goal[0]) + abs(nxt[1] - goal[1])
                came[nxt] = cur
                heappush(frontier, (new_cost + h, h, next(seq), nxt))

    return [], len(explored_order), explored_order


def _dijkstra_trace(grid, start, goal, blocked=None):
    blocked = set(blocked) if blocked else set()
    if not _is_valid_cell(grid, start, blocked) or not _is_valid_cell(grid, goal, blocked):
        return [], 0, []

    seq = count()
    frontier = [(0, next(seq), start)]
    came = {start: None}
    cost = {start: 0}
    closed = set()
    explored_order = []

    while frontier:
        cur_cost, _, cur = heappop(frontier)
        if cur in closed:
            continue
        closed.add(cur)
        explored_order.append(cur)
        if cur == goal:
            return reconstruct(came, goal), len(explored_order), explored_order
        for nxt in neighbors(grid, cur, blocked):
            if nxt in closed:
                continue
            new_cost = cur_cost + 1
            if nxt not in cost or new_cost < cost[nxt]:
                cost[nxt] = new_cost
                came[nxt] = cur
                heappush(frontier, (new_cost, next(seq), nxt))

    return [], len(explored_order), explored_order


def _bfs_trace(grid, start, goal, blocked=None):
    blocked = set(blocked) if blocked else set()
    if not _is_valid_cell(grid, start, blocked) or not _is_valid_cell(grid, goal, blocked):
        return [], 0, []

    q = deque([start])
    came = {start: None}
    explored_order = []

    while q:
        cur = q.popleft()
        explored_order.append(cur)
        if cur == goal:
            return reconstruct(came, goal), len(explored_order), explored_order
        for nxt in neighbors(grid, cur, blocked):
            if nxt not in came:
                came[nxt] = cur
                q.append(nxt)

    return [], len(explored_order), explored_order


def astar(grid, start, goal, blocked=None):
    """Run A* with Manhattan heuristic; returns (path, expanded_node_count)."""
    path, expanded, _ = _astar_trace(grid, start, goal, blocked)
    return path, expanded


def dijkstra(grid, start, goal, blocked=None):
    """Run Dijkstra shortest-path search; returns (path, expanded_node_count)."""
    path, expanded, _ = _dijkstra_trace(grid, start, goal, blocked)
    return path, expanded


def bfs(grid, start, goal, blocked=None):
    """Run Breadth-First Search; returns (path, expanded_node_count)."""
    path, expanded, _ = _bfs_trace(grid, start, goal, blocked)
    return path, expanded


def run_search(algorithm, grid, start, goal, blocked=None):
    """Run named algorithm ('A*', 'Dijkstra', 'BFS') and return (path, expanded, explored_order)."""
    key = (algorithm or 'A*').strip().lower()
    if key in ('a*', 'astar'):
        return _astar_trace(grid, start, goal, blocked)
    if key == 'dijkstra':
        return _dijkstra_trace(grid, start, goal, blocked)
    if key == 'bfs':
        return _bfs_trace(grid, start, goal, blocked)
    raise ValueError(f'Unknown pathfinding algorithm: {algorithm}')
