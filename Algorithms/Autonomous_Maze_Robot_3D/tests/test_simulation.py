"""Unit and integration verification tests for Autonomous Maze Robot 3D."""
import ast
import importlib.util
import pathlib
import unittest

from maze_robot.algorithms import astar, bfs, dijkstra, run_search
from maze_robot.maze import MAP_NAMES, build_maze, build_named_map, count_open_cells

ROOT = pathlib.Path(__file__).resolve().parent.parent
HAS_PANDA3D = importlib.util.find_spec('panda3d') is not None


class TestSyntaxAndStructure(unittest.TestCase):
    def test_all_python_files_parse_cleanly(self):
        py_files = list(ROOT.rglob('*.py'))
        self.assertGreaterEqual(len(py_files), 7)
        for path in py_files:
            source = path.read_text(encoding='utf-8')
            ast.parse(source, filename=str(path))

    def test_simulation_actions_have_no_keyboard_shortcuts(self):
        source = (ROOT / 'main.py').read_text(encoding='utf-8')
        hud_source = (ROOT / 'maze_robot' / 'hud.py').read_text(encoding='utf-8')
        keyboard_events = (
            "'space'", "'r'", "'o'", "'c'", "'f'", "'v'", "'h'", "'m'",
            "'['", "']'", "'1'", "'2'", "'3'", "'shift-mouse1'",
        )
        for event in keyboard_events:
            self.assertNotIn(f"self.accept({event}", source)
        self.assertNotIn('_toggle_run_pause', source)
        self.assertNotIn('_on_toggle_cell_obstacle', source)
        self.assertNotIn('ALGORITHM_HINTS', hud_source)
        self.assertNotIn('update_metrics', hud_source)
        self.assertNotIn('LIVE TELEMETRY', hud_source)
        self.assertNotIn('PATH          ', hud_source)
        self.assertNotIn('_refresh_metrics', source)

    def test_secondary_minimap_panel_is_removed(self):
        source = (ROOT / 'main.py').read_text(encoding='utf-8')
        self.assertNotIn('minimap', source.lower())
        self.assertFalse((ROOT / 'maze_robot' / 'minimap.py').exists())

    def test_hud_keeps_the_existing_simulation_controls(self):
        hud_source = (ROOT / 'maze_robot' / 'hud.py').read_text(encoding='utf-8')
        required_controls = (
            'self.app.start_sim', 'self.app.pause_sim', 'self.app.reset_sim',
            'self.app.decrease_speed', 'self.app.increase_speed',
            'self.app.add_obstacle', 'self.app.clear_obstacles',
            'self.app.toggle_follow_camera', 'self.app.reset_camera_view',
            'self.app.select_map', 'self.app.select_algorithm',
        )
        for control in required_controls:
            self.assertIn(control, hud_source)
        self.assertIn('MAP SELECTION', hud_source)
        self.assertIn('PATHFINDING ALGORITHM', hud_source)
        self.assertIn('DirectOptionMenu', hud_source)
        self.assertIn('self.map_menu = self._option_menu', hud_source)
        self.assertIn('self.alg_menu = self._option_menu', hud_source)


class TestMazeGeneration(unittest.TestCase):
    def test_deterministic_and_bounded(self):
        g1, s1, e1 = build_maze(19, 25, seed=12)
        g2, s2, e2 = build_maze(19, 25, seed=12)
        self.assertEqual(g1, g2)
        self.assertEqual(s1, s2)
        self.assertEqual(e1, e2)
        self.assertEqual(len(g1), 19)
        self.assertEqual(len(g1[0]), 25)
        self.assertEqual(g1[s1[0]][s1[1]], 0)
        self.assertEqual(g1[e1[0]][e1[1]], 0)

        for c in range(25):
            self.assertEqual(g1[0][c], 1)
            self.assertEqual(g1[18][c], 1)
        for r in range(19):
            self.assertEqual(g1[r][0], 1)
            self.assertEqual(g1[r][24], 1)

    def test_even_dimensions_adjusted_to_odd(self):
        grid, _, _ = build_maze(18, 24, seed=7)
        self.assertEqual(len(grid), 19)
        self.assertEqual(len(grid[0]), 25)

    def test_three_distinct_maps_connected_and_solvable(self):
        self.assertEqual(len(MAP_NAMES), 3)
        grids = {}
        starts = {}
        goals = {}
        for name in MAP_NAMES:
            grid, start, goal = build_named_map(name)
            grids[name] = grid
            starts[name] = start
            goals[name] = goal
            rows, cols = len(grid), len(grid[0])

            # Outer boundary remains sealed and endpoints are traversable
            for c in range(cols):
                self.assertEqual(grid[0][c], 1)
                self.assertEqual(grid[rows - 1][c], 1)
            for r in range(rows):
                self.assertEqual(grid[r][0], 1)
                self.assertEqual(grid[r][cols - 1], 1)
            self.assertEqual(grid[start[0]][start[1]], 0)
            self.assertEqual(grid[goal[0]][goal[1]], 0)
            self.assertGreater(count_open_cells(grid), 150)

            # All three algorithms find optimal paths, and A* explores fewer nodes
            results = {alg: run_search(alg, grid, start, goal) for alg in ('A*', 'Dijkstra', 'BFS')}
            lengths = {alg: len(res[0]) for alg, res in results.items()}
            self.assertGreater(lengths['A*'], 10)
            self.assertEqual(lengths['A*'], lengths['Dijkstra'])
            self.assertEqual(lengths['Dijkstra'], lengths['BFS'])
            self.assertLess(results['A*'][1], results['Dijkstra'][1])
            self.assertLess(results['A*'][1], results['BFS'][1])

            # Dynamic obstacles along the optimal route yield valid alternative paths
            base_path = results['A*'][0]
            for idx in (3, len(base_path) // 2, len(base_path) - 4):
                alt_path, _, _ = run_search('A*', grid, start, goal, {base_path[idx]})
                self.assertGreaterEqual(len(alt_path), len(base_path))
                self.assertEqual(alt_path[0], start)
                self.assertEqual(alt_path[-1], goal)

        # Ensure maps are genuinely distinct in layout and start/goal topology
        self.assertNotEqual(grids[MAP_NAMES[0]], grids[MAP_NAMES[1]])
        self.assertNotEqual(starts[MAP_NAMES[0]], starts[MAP_NAMES[1]])
        self.assertNotEqual(starts[MAP_NAMES[1]], starts[MAP_NAMES[2]])
        self.assertNotEqual(len(grids[MAP_NAMES[0]]), len(grids[MAP_NAMES[2]]))


class TestPathfindingAlgorithms(unittest.TestCase):
    def setUp(self):
        self.grid, self.start, self.goal = build_maze(19, 25, seed=12)

    def _assert_valid_path(self, path, blocked=None):
        blocked = blocked or set()
        self.assertGreater(len(path), 0)
        self.assertEqual(path[0], self.start)
        self.assertEqual(path[-1], self.goal)
        for i, cell in enumerate(path):
            r, c = cell
            self.assertEqual(self.grid[r][c], 0)
            self.assertNotIn(cell, blocked)
            if i > 0:
                pr, pc = path[i - 1]
                self.assertEqual(abs(r - pr) + abs(c - pc), 1)

    def test_all_algorithms_find_optimal_path(self):
        p_astar, exp_astar = astar(self.grid, self.start, self.goal)
        p_dijk, exp_dijk = dijkstra(self.grid, self.start, self.goal)
        p_bfs, exp_bfs = bfs(self.grid, self.start, self.goal)

        self._assert_valid_path(p_astar)
        self._assert_valid_path(p_dijk)
        self._assert_valid_path(p_bfs)

        self.assertEqual(len(p_astar), len(p_dijk))
        self.assertEqual(len(p_dijk), len(p_bfs))
        self.assertLess(exp_astar, exp_dijk)
        self.assertLess(exp_astar, exp_bfs)

    def test_run_search_trace_consistency(self):
        for alg in ('A*', 'Dijkstra', 'BFS'):
            path, expanded, trace = run_search(alg, self.grid, self.start, self.goal)
            self._assert_valid_path(path)
            self.assertEqual(expanded, len(trace))
            self.assertEqual(len(trace), len(set(trace)))
            self.assertEqual(trace[0], self.start)
            self.assertEqual(trace[-1], self.goal)

    def test_dynamic_obstacle_replanning_and_full_blockade(self):
        base_path, _, _ = run_search('A*', self.grid, self.start, self.goal)
        obstacle = base_path[len(base_path) // 2]
        blocked = {obstacle}

        for alg in ('A*', 'Dijkstra', 'BFS'):
            alt_path, _, _ = run_search(alg, self.grid, self.start, self.goal, blocked)
            self._assert_valid_path(alt_path, blocked=blocked)
            self.assertGreaterEqual(len(alt_path), len(base_path))

        sr, sc = self.start
        seal = {(sr - 1, sc), (sr + 1, sc), (sr, sc - 1), (sr, sc + 1)}
        for alg in ('A*', 'Dijkstra', 'BFS'):
            empty_path, _, _ = run_search(alg, self.grid, self.start, self.goal, seal)
            self.assertEqual(empty_path, [])

    def test_repeated_plan_clear_cycles_deterministic(self):
        base_path, base_exp, _ = run_search('A*', self.grid, self.start, self.goal)
        blocked = set()
        for step in (4, 8, 12):
            blocked.add(base_path[step])
            run_search('A*', self.grid, self.start, self.goal, blocked)
        blocked.clear()
        restored_path, restored_exp, _ = run_search('A*', self.grid, self.start, self.goal, blocked)
        self.assertEqual(restored_path, base_path)
        self.assertEqual(restored_exp, base_exp)


@unittest.skipUnless(HAS_PANDA3D, 'Panda3D not installed in headless container')
class TestRobotWithPanda3D(unittest.TestCase):
    def test_heading_conventions(self):
        from maze_robot.robot_model import direction_to_heading_deg, shortest_angle_deg

        self.assertAlmostEqual(direction_to_heading_deg(0, 1), 0.0)
        self.assertAlmostEqual(direction_to_heading_deg(1, 0), -90.0)
        self.assertAlmostEqual(direction_to_heading_deg(-1, 0), 90.0)
        self.assertAlmostEqual(abs(direction_to_heading_deg(0, -1)), 180.0)
        self.assertAlmostEqual(shortest_angle_deg(-170.0, 170.0), 20.0)
        self.assertAlmostEqual(shortest_angle_deg(170.0, -170.0), -20.0)


if __name__ == '__main__':
    unittest.main()
