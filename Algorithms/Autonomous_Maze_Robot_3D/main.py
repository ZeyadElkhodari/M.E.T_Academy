"""Autonomous Maze Robot - 3D Panda3D simulation."""
import math
from direct.showbase.ShowBase import ShowBase
from panda3d.core import (
    AmbientLight,
    AntialiasAttrib,
    ClockObject,
    DirectionalLight,
    Geom,
    GeomNode,
    GeomTriangles,
    GeomVertexData,
    GeomVertexFormat,
    GeomVertexWriter,
    LineSegs,
    Point3,
    TransparencyAttrib,
    Vec3,
    Vec4,
    loadPrcFileData,
)

from maze_robot.algorithms import run_search
from maze_robot.hud import SimulationHUD
from maze_robot.maze import MAP_NAMES, build_named_map
from maze_robot.procedural_meshes import (
    create_concrete_texture,
    create_floor_texture,
    create_hazard_texture,
    make_box,
    make_cylinder,
    make_sphere,
    make_torus,
)
from maze_robot.robot_model import AutonomousRobot, direction_to_heading_deg, shortest_angle_deg

loadPrcFileData('', 'window-title Autonomous Maze Robot | 3D Simulation')
loadPrcFileData('', 'win-size 1440 900')
loadPrcFileData('', 'sync-video true')
loadPrcFileData('', 'depth-bits 24')
loadPrcFileData('', 'framebuffer-multisample 1')
loadPrcFileData('', 'multisamples 4')

CELL = 1.0
WALL_H = 1.15
LIDAR_RAYS = 24
LIDAR_MAX_RANGE = 3.5
PATH_DOT_SPACING = 1.0 / 3.0


def sample_dotted_path(points, spacing=PATH_DOT_SPACING):
    """Sample evenly spaced (x, y) positions along a 2D polyline including turns."""
    if not points:
        return []
    if len(points) == 1:
        return [tuple(points[0])]

    dots = []
    acc = 0.0
    k = 0
    target_d = 0.0
    for i in range(len(points) - 1):
        ax, ay = points[i]
        bx, by = points[i + 1]
        seg_len = math.hypot(bx - ax, by - ay)
        if seg_len < 1e-8:
            continue
        while target_d <= acc + seg_len + 1e-7:
            t = max(0.0, min(1.0, (target_d - acc) / seg_len))
            dots.append((ax + (bx - ax) * t, ay + (by - ay) * t))
            k += 1
            target_d = k * spacing
        acc += seg_len
    return dots


class MazeRobotApp(ShowBase):
    """Complete 3D Panda3D robotics path-planning and LiDAR simulation."""

    def __init__(self):
        super().__init__()
        self.disableMouse()
        self._clock = ClockObject.getGlobalClock()
        # Deep navy external studio environment (#101B2D)
        self.setBackgroundColor(0.063, 0.106, 0.176, 1.0)
        self.render.setAntialias(AntialiasAttrib.MAuto)

        self.current_map = MAP_NAMES[0]
        self.maze, self.start, self.goal = build_named_map(self.current_map)
        self.rows, self.cols = len(self.maze), len(self.maze[0])

        self.dynamic_walls = set()
        self.wall_nodes = {}
        self.detected_obstacles = set()

        self.algorithm = 'A*'
        self.path = []
        self.explored_cells = []
        self.path_index = 0
        self.running = False
        self.paused = False
        self.speed = 2.4
        self.min_speed = 0.8
        self.max_speed = 5.2
        self.speed_step = 0.4
        self.turn_speed_deg = 420.0

        # Procedural textures cached once
        self.tex_concrete = create_concrete_texture()
        self.tex_floor = create_floor_texture()
        self.tex_hazard = create_hazard_texture()

        # Camera state
        self.cam_yaw_deg = -36.0
        self.cam_pitch_deg = 44.0
        self.cam_distance = 39.0
        self.cam_target = Point3(-1.85, 0.0, 0.15)
        self.follow_robot = False
        self._drag_mode = None
        self._last_mouse = (0.0, 0.0)
        self._last_aspect = 0.0

        self._build_lighting()
        self._build_world()
        self._build_markers()
        self._build_robot()
        self._build_lidar()

        self.hud = SimulationHUD(self)
        self.hud.set_map(self.current_map)
        self.hud.set_speed(self.speed)

        self._setup_controls()
        self.reset_camera_view()

        self.plan_path()
        self._sync_status('READY')

        self.accept('window-event', self._on_window_event)
        self.taskMgr.add(self.update, 'simulation-update')
        self.taskMgr.add(self._layout_task, 'responsive-layout')

    # ------------------------------------------------------------------
    # Lighting, World & Markers
    # ------------------------------------------------------------------
    def _build_lighting(self):
        amb = AmbientLight('soft-ambient')
        amb.setColor(Vec4(0.54, 0.56, 0.59, 1.0))
        self.render.setLight(self.render.attachNewNode(amb))

        sun = DirectionalLight('key-sun-light')
        sun.setColor(Vec4(0.90, 0.91, 0.93, 1.0))
        sun.setShadowCaster(True, 2048, 2048)
        sun.getLens().setFilmSize(42, 42)
        sun.getLens().setNearFar(8, 78)
        sun_np = self.render.attachNewNode(sun)
        sun_np.setPos(18, -22, 30)
        sun_np.lookAt(0, 0, 0)
        self.render.setLight(sun_np)

        fill = DirectionalLight('cool-fill-light')
        fill.setColor(Vec4(0.24, 0.28, 0.36, 1.0))
        fill_np = self.render.attachNewNode(fill)
        fill_np.setPos(-16, 18, 16)
        fill_np.lookAt(0, 0, 0)
        self.render.setLight(fill_np)

        self.render.setShaderAuto()

    def cell_pos(self, cell):
        r, c = cell
        return (c - (self.cols - 1) / 2.0) * CELL, ((self.rows - 1) / 2.0 - r) * CELL

    def world_to_cell(self, wx, wy):
        c = int(round(wx + (self.cols - 1) / 2.0))
        r = int(round((self.rows - 1) / 2.0 - wy))
        return r, c

    def _build_world(self):
        self.floor_root = self.render.attachNewNode('floor-slab-root')
        self.static_walls_root = self.render.attachNewNode('static-walls-root')
        self.dynamic_walls_root = self.render.attachNewNode('dynamic-walls-root')
        self.explored_root = self.render.attachNewNode('explored-cells-root')
        self.explored_root.setTransparency(TransparencyAttrib.MAlpha)
        self.explored_root.setLightOff()
        self.explored_root.setShaderOff()

        self.path_root = self.render.attachNewNode('solution-path-root')
        self.path_root.setTransparency(TransparencyAttrib.MAlpha)
        self.path_root.setLightOff()
        self.path_root.setShaderOff()

        self._build_floor_and_grid()
        self._build_static_walls()

    def _build_floor_and_grid(self):
        self.floor_root.node().removeAllChildren()

        # Subtle dark navy studio plinth framing the light concrete maze slab
        plinth = make_box(
            self.floor_root,
            'navy-studio-plinth',
            (self.cols * 0.5 + 1.65, self.rows * 0.5 + 1.65, 0.16),
            color=(0.086, 0.137, 0.216, 1.0),
        )
        plinth.setPos(0, 0, -0.26)

        plinth_trim = make_box(
            self.floor_root,
            'navy-plinth-trim',
            (self.cols * 0.5 + 1.48, self.rows * 0.5 + 1.48, 0.03),
            color=(0.180, 0.255, 0.355, 1.0),
        )
        plinth_trim.setPos(0, 0, -0.095)

        # Light concrete maze floor (#E6E8ED) with top at z = 0.0
        floor = make_box(
            self.floor_root,
            'concrete-floor',
            (self.cols * 0.5 + 1.1, self.rows * 0.5 + 1.1, 0.07),
            color=(0.902, 0.910, 0.929, 1.0),
            texture=self.tex_floor,
            uv_scale=(self.cols + 2.2, self.rows + 2.2, 1.0),
        )
        floor.setPos(0, 0, -0.07)

        # Subtle architectural grid lines aligned with maze cells
        lines = LineSegs('floor-cell-grid')
        lines.setColor(0.68, 0.71, 0.75, 0.36)
        lines.setThickness(1.0)
        x0, x1 = -self.cols / 2.0, self.cols / 2.0
        y0, y1 = -self.rows / 2.0, self.rows / 2.0
        for c in range(self.cols + 1):
            x = x0 + c * CELL
            lines.moveTo(x, y0, 0.002)
            lines.drawTo(x, y1, 0.002)
        for r in range(self.rows + 1):
            y = y0 + r * CELL
            lines.moveTo(x0, y, 0.002)
            lines.drawTo(x1, y, 0.002)
        grid_np = self.floor_root.attachNewNode(lines.create())
        grid_np.setTransparency(TransparencyAttrib.MAlpha)
        grid_np.setLightOff()
        grid_np.setShaderOff()

    def _build_static_walls(self):
        self.static_walls_root.node().removeAllChildren()
        wall_color = (0.74, 0.76, 0.78, 1.0)
        coping_color = (0.82, 0.84, 0.86, 1.0)

        for r in range(self.rows):
            c = 0
            while c < self.cols:
                if self.maze[r][c] != 1:
                    c += 1
                    continue
                begin = c
                while c + 1 < self.cols and self.maze[r][c + 1] == 1:
                    c += 1
                run_len = c - begin + 1
                x = ((begin + c) / 2.0 - (self.cols - 1) / 2.0) * CELL
                y = ((self.rows - 1) / 2.0 - r) * CELL

                wall = make_box(
                    self.static_walls_root,
                    f'concrete-wall-{r}-{begin}',
                    (run_len * 0.5 * CELL, 0.50 * CELL, WALL_H * 0.5),
                    color=wall_color,
                    texture=self.tex_concrete,
                    uv_scale=(float(run_len), 1.0, WALL_H),
                )
                wall.setPos(x, y, WALL_H * 0.5)

                # Subtle architectural coping trim along wall top
                coping = make_box(
                    self.static_walls_root,
                    f'wall-coping-{r}-{begin}',
                    (run_len * 0.5 * CELL + 0.015, 0.515 * CELL, 0.025),
                    color=coping_color,
                    texture=self.tex_concrete,
                    uv_scale=(float(run_len), 1.0, 0.2),
                )
                coping.setPos(x, y, WALL_H + 0.025)
                c += 1

        self.static_walls_root.flattenStrong()

    def _build_markers(self):
        self.markers_root = self.render.attachNewNode('zone-markers-root')
        self._rebuild_markers()

    def _rebuild_markers(self):
        self.markers_root.node().removeAllChildren()

        # Distinctive cyan-teal Start Zone pad
        start_root = self.markers_root.attachNewNode('start-zone')
        sx, sy = self.cell_pos(self.start)
        start_pad = make_box(start_root, 'start-pad', (0.38, 0.38, 0.008), (0.20, 0.68, 0.85, 0.42))
        start_pad.setPos(sx, sy, 0.009)
        start_pad.setTransparency(TransparencyAttrib.MAlpha)
        start_pad.setLightOff()
        start_pad.setShaderOff()

        start_ring = make_torus(start_root, 'start-ring', 0.33, 0.022, (0.28, 0.82, 0.98, 1.0), segments=32, sides=8)
        start_ring.setPos(sx, sy, 0.022)
        start_ring.setLightOff()
        start_ring.setShaderOff()

        # Emerald-green Destination Goal Zone
        goal_root = self.markers_root.attachNewNode('goal-zone')
        gx, gy = self.cell_pos(self.goal)
        goal_pad = make_box(goal_root, 'goal-pad', (0.40, 0.40, 0.009), (0.22, 0.95, 0.48, 0.42))
        goal_pad.setPos(gx, gy, 0.009)
        goal_pad.setTransparency(TransparencyAttrib.MAlpha)
        goal_pad.setLightOff()
        goal_pad.setShaderOff()

        self.goal_ring = make_torus(goal_root, 'goal-ring', 0.35, 0.030, (0.30, 1.0, 0.55, 1.0), segments=36, sides=10)
        self.goal_ring.setPos(gx, gy, 0.04)
        self.goal_ring.setLightOff()
        self.goal_ring.setShaderOff()

        self.goal_beacon = goal_root.attachNewNode('goal-beacon')
        self.goal_beacon.setPos(gx, gy, 0.0)
        pin = make_sphere(self.goal_beacon, 'goal-pin', 0.125, (0.08, 0.65, 0.28, 1.0))
        pin.setPos(0, 0, 0.52)
        pin.setScale(1.0, 1.0, 1.65)
        tip = make_sphere(self.goal_beacon, 'goal-tip', 0.075, (0.42, 1.0, 0.62, 1.0))
        tip.setPos(0, 0, 0.76)
        tip.setLightOff()
        tip.setShaderOff()

    def _build_robot(self):
        self.robot = AutonomousRobot(self.render)
        self.robot_cell = self.start
        sx, sy = self.cell_pos(self.start)
        self.robot.set_pose(sx, sy, 0.0)

    def _build_lidar(self):
        self.lidar_lines_np = self.render.attachNewNode('lidar-rays-root')
        self.lidar_lines_np.setTransparency(TransparencyAttrib.MAlpha)
        self.lidar_lines_np.setLightOff()
        self.lidar_lines_np.setShaderOff()

        self.lidar_hits_root = self.render.attachNewNode('lidar-hits-root')
        self.lidar_hits_root.setTransparency(TransparencyAttrib.MAlpha)
        self.lidar_hits_root.setLightOff()
        self.lidar_hits_root.setShaderOff()

        # Pre-allocate pooled hit spheres so zero nodes are allocated per frame
        self.lidar_hit_dots = []
        for i in range(LIDAR_RAYS):
            dot = make_sphere(self.lidar_hits_root, f'lidar-hit-{i}', 0.045, (0.35, 0.85, 1.0, 0.90), rings=6, segments=10)
            dot.hide()
            self.lidar_hit_dots.append(dot)

        self._update_lidar()

    # ------------------------------------------------------------------
    # LiDAR Raycasting (2D Grid DDA from exact turret world coordinates)
    # ------------------------------------------------------------------
    def _ray_cast_dda(self, wx0, wy0, dx, dy, max_dist):
        """Exact 2D DDA grid raycast returning (distance, hit_type, hit_cell)."""
        gx = wx0 + (self.cols - 1) / 2.0 + 0.5
        gy = (self.rows - 1) / 2.0 + 0.5 - wy0
        dgx = dx
        dgy = -dy

        col = int(math.floor(gx))
        row = int(math.floor(gy))

        if abs(dgx) < 1e-8:
            delta_x = 1e9
            step_x = 0
            side_x = 1e9
        else:
            delta_x = abs(1.0 / dgx)
            if dgx < 0:
                step_x = -1
                side_x = (gx - col) * delta_x
            else:
                step_x = 1
                side_x = (col + 1.0 - gx) * delta_x

        if abs(dgy) < 1e-8:
            delta_y = 1e9
            step_y = 0
            side_y = 1e9
        else:
            delta_y = abs(1.0 / dgy)
            if dgy < 0:
                step_y = -1
                side_y = (gy - row) * delta_y
            else:
                step_y = 1
                side_y = (row + 1.0 - gy) * delta_y

        dist = 0.0
        while dist < max_dist:
            if side_x < side_y:
                dist = side_x
                side_x += delta_x
                col += step_x
            else:
                dist = side_y
                side_y += delta_y
                row += step_y

            if dist >= max_dist:
                break
            if row < 0 or col < 0 or row >= self.rows or col >= self.cols:
                return dist, 'static', (row, col)
            if self.maze[row][col] == 1:
                return dist, 'static', (row, col)
            if (row, col) in self.dynamic_walls:
                return dist, 'dynamic', (row, col)

        return max_dist, 'none', None

    def _update_lidar(self):
        self.lidar_lines_np.node().removeAllChildren()
        origin = self.robot.lidar_world_origin()
        phase_deg = self.robot.lidar_turret.getH()

        seg = LineSegs('lidar-sweep')
        seg.setThickness(1.4)

        detected_this_frame = set()
        for i in range(LIDAR_RAYS):
            angle = math.radians(i * (360.0 / LIDAR_RAYS) + phase_deg)
            dx, dy = math.cos(angle), math.sin(angle)
            dist, hit_type, hit_cell = self._ray_cast_dda(origin.x, origin.y, dx, dy, LIDAR_MAX_RANGE)
            end_pt = origin + Vec3(dx * dist, dy * dist, 0.0)

            if hit_type == 'dynamic':
                seg.setColor(1.0, 0.45, 0.25, 0.65)
                detected_this_frame.add(hit_cell)
                dot = self.lidar_hit_dots[i]
                dot.setPos(end_pt)
                dot.setColor(1.0, 0.42, 0.22, 0.98)
                dot.setScale(1.35)
                dot.show()
            elif hit_type == 'static':
                seg.setColor(0.36, 0.78, 1.0, 0.30)
                dot = self.lidar_hit_dots[i]
                dot.setPos(end_pt)
                dot.setColor(0.42, 0.86, 1.0, 0.78)
                dot.setScale(0.90)
                dot.show()
            else:
                seg.setColor(0.36, 0.78, 1.0, 0.16)
                self.lidar_hit_dots[i].hide()

            seg.moveTo(origin)
            seg.drawTo(end_pt)

        self.lidar_lines_np.attachNewNode(seg.create())
        if detected_this_frame:
            new_hits = detected_this_frame - self.detected_obstacles
            if new_hits:
                self.detected_obstacles |= new_hits

    # ------------------------------------------------------------------
    # Camera Controls (Orbit, Pan, Zoom, Auto-Fit, Robot Follow)
    # ------------------------------------------------------------------
    def _setup_controls(self):
        """Register mouse-only camera controls; simulation actions use the HUD."""
        self.accept('mouse1', self._on_mouse_down, ['orbit'])
        self.accept('mouse1-up', self._on_mouse_up, ['orbit'])
        self.accept('mouse3', self._on_mouse_down, ['pan'])
        self.accept('mouse3-up', self._on_mouse_up, ['pan'])
        self.accept('mouse2', self._on_mouse_down, ['pan'])
        self.accept('mouse2-up', self._on_mouse_up, ['pan'])
        self.accept('wheel_up', self._on_zoom, [-2.2])
        self.accept('wheel_down', self._on_zoom, [2.2])


    def _is_pointer_over_ui(self, aspect_x, aspect_y):
        return self.hud.is_pointer_over_hud(aspect_x, aspect_y)

    def _on_mouse_down(self, mode):
        if not self.mouseWatcherNode.hasMouse():
            return
        m = self.mouseWatcherNode.getMouse()
        aspect = max(1.0, self.getAspectRatio())
        if self._is_pointer_over_ui(m.x * aspect, m.y):
            return
        self._drag_mode = mode
        self._last_mouse = (m.x, m.y)

    def _on_mouse_up(self, mode):
        if self._drag_mode == mode:
            self._drag_mode = None

    def _on_zoom(self, delta):
        self.cam_distance = max(7.0, min(72.0, self.cam_distance + delta))
        self._apply_camera()

    def reset_camera_view(self):
        self.follow_robot = False
        self.hud.set_follow_label(False)
        aspect = max(1.0, self.getAspectRatio())
        extent = max(self.cols, self.rows)
        self.cam_yaw_deg = -36.0
        self.cam_pitch_deg = 44.0
        self.cam_distance = extent * (1.76 if aspect < 1.45 else 1.56)
        # Keep the complete maze centered cleanly in the viewport right of the HUD
        hud_offset = -1.85 if self.hud.visible else 0.0
        self.cam_target = Point3(hud_offset, 0.0, 0.15)
        self._apply_camera()

    def toggle_follow_camera(self):
        self.follow_robot = not self.follow_robot
        self.hud.set_follow_label(self.follow_robot)
        if self.follow_robot:
            self.cam_distance = min(self.cam_distance, 15.5)

    def _apply_camera(self):
        self.camLens.setFov(40)
        yaw = math.radians(self.cam_yaw_deg)
        pitch = math.radians(self.cam_pitch_deg)
        horiz = math.cos(pitch)
        offset = Vec3(
            math.sin(yaw) * horiz,
            -math.cos(yaw) * horiz,
            math.sin(pitch),
        ) * self.cam_distance
        self.camera.setPos(self.cam_target + offset)
        self.camera.lookAt(self.cam_target)

    def _update_camera(self, dt):
        if self._drag_mode is not None and self.mouseWatcherNode.hasMouse():
            m = self.mouseWatcherNode.getMouse()
            dx = m.x - self._last_mouse[0]
            dy = m.y - self._last_mouse[1]
            self._last_mouse = (m.x, m.y)

            if self._drag_mode == 'orbit':
                self.cam_yaw_deg = (self.cam_yaw_deg - dx * 150.0) % 360.0
                self.cam_pitch_deg = max(18.0, min(82.0, self.cam_pitch_deg - dy * 120.0))
            elif self._drag_mode == 'pan':
                if self.follow_robot:
                    self.follow_robot = False
                    self.hud.set_follow_label(False)
                yaw = math.radians(self.cam_yaw_deg)
                right = Vec3(math.cos(yaw), math.sin(yaw), 0.0)
                forward = Vec3(-math.sin(yaw), math.cos(yaw), 0.0)
                pan_scale = self.cam_distance * 0.65
                self.cam_target -= right * (dx * pan_scale) + forward * (dy * pan_scale)
                self.cam_target.x = max(-self.cols * 0.65, min(self.cols * 0.65, self.cam_target.x))
                self.cam_target.y = max(-self.rows * 0.65, min(self.rows * 0.65, self.cam_target.y))

        if self.follow_robot:
            rpos = self.robot.root.getPos()
            desired = Point3(rpos.x, rpos.y, 0.35)
            blend = min(1.0, dt * 6.0)
            self.cam_target = self.cam_target + (desired - self.cam_target) * blend

        self._apply_camera()

    def _on_window_event(self, window):
        if window is None or window.isClosed():
            return
        if window.getXSize() <= 0 or window.getYSize() <= 0:
            return
        aspect = self.getAspectRatio()
        if abs(aspect - self._last_aspect) > 0.01:
            self._last_aspect = aspect
            self._position_hud()
            if not self.follow_robot:
                self.reset_camera_view()

    def _position_hud(self):
        aspect = self.getAspectRatio()
        if hasattr(self, 'hud'):
            self.hud.position(aspect)

    def _layout_task(self, task):
        if self.win and not self.win.isClosed() and self.win.getYSize() > 0:
            aspect = self.getAspectRatio()
            if abs(aspect - self._last_aspect) > 0.01:
                self._last_aspect = aspect
                self._position_hud()
                if not self.follow_robot:
                    self.reset_camera_view()
        return task.cont

    # ------------------------------------------------------------------
    # Pathfinding, Map Switching, Speed & Simulation Controls
    # ------------------------------------------------------------------
    def select_map(self, map_name):
        if map_name not in MAP_NAMES:
            return
        self.current_map = map_name
        self.running = False
        self.paused = False
        self.hud.set_pause_label(False)
        self.hud.set_map(map_name)

        self._remove_all_dynamic_wall_nodes()
        self.dynamic_walls.clear()
        self.detected_obstacles.clear()
        self.explored_root.node().removeAllChildren()
        self.path_root.node().removeAllChildren()

        self.maze, self.start, self.goal = build_named_map(map_name)
        self.rows, self.cols = len(self.maze), len(self.maze[0])

        self._build_floor_and_grid()
        self._build_static_walls()
        self._rebuild_markers()

        self.robot_cell = self.start
        sx, sy = self.cell_pos(self.start)
        self.robot.set_pose(sx, sy, 0.0)

        self.reset_camera_view()
        self.plan_path()
        self._sync_status('READY')
        self._update_lidar()

    def increase_speed(self):
        self.set_speed(self.speed + self.speed_step)

    def decrease_speed(self):
        self.set_speed(self.speed - self.speed_step)

    def set_speed(self, value):
        self.speed = round(max(self.min_speed, min(self.max_speed, float(value))), 2)
        if hasattr(self, 'hud'):
            self.hud.set_speed(self.speed)

    def select_algorithm(self, choice):
        self.algorithm = choice
        self.hud.set_algorithm(choice)
        self.plan_path(from_motion=self.running)

    def _sync_status(self, state_key):
        self.hud.set_status(state_key)
        led_colors = {
            'READY': ((0.28, 0.86, 1.0, 1.0), (0.55, 0.22, 0.25, 1.0)),
            'PATH PLANNED': ((0.61, 0.55, 1.0, 1.0), (0.55, 0.22, 0.25, 1.0)),
            'NAVIGATING': ((0.22, 0.92, 0.78, 1.0), (0.92, 0.30, 0.26, 1.0)),
            'REPLANNING': ((0.78, 0.48, 1.0, 1.0), (0.78, 0.48, 1.0, 1.0)),
            'PAUSED': ((0.95, 0.72, 0.29, 1.0), (0.95, 0.72, 0.29, 1.0)),
            'MISSION COMPLETE': ((0.21, 0.79, 0.56, 1.0), (0.21, 0.79, 0.56, 1.0)),
            'NO PATH FOUND': ((1.0, 0.34, 0.34, 1.0), (1.0, 0.20, 0.20, 1.0)),
        }
        front_col, rear_col = led_colors.get(
            state_key, ((0.28, 0.86, 1.0, 1.0), (0.55, 0.22, 0.25, 1.0))
        )
        self.robot.set_status_color(front_col, rear_col)

    def _build_explored_visuals(self, explored_order):
        self.explored_root.node().removeAllChildren()
        cells = [c for c in explored_order if c not in (self.start, self.goal, self.robot_cell)]
        if not cells:
            return

        vdata = GeomVertexData('explored-cells', GeomVertexFormat.getV3c4(), Geom.UHStatic)
        vertex = GeomVertexWriter(vdata, 'vertex')
        color = GeomVertexWriter(vdata, 'color')
        tris = GeomTriangles(Geom.UHStatic)

        total = max(1, len(cells) - 1)
        half = 0.37
        z = 0.005
        idx = 0
        for i, cell in enumerate(cells):
            t = i / total
            # Subtle cool navy-indigo expansion wash keeping black path dots crisp
            r_col = 0.46 + 0.14 * t
            g_col = 0.54 - 0.02 * t
            b_col = 0.76 + 0.16 * t
            a_col = 0.22 + 0.10 * t
            cx, cy = self.cell_pos(cell)
            corners = (
                (cx - half, cy - half, z),
                (cx + half, cy - half, z),
                (cx + half, cy + half, z),
                (cx - half, cy + half, z),
            )
            for vx, vy, vz in corners:
                vertex.addData3(vx, vy, vz)
                color.addData4(r_col, g_col, b_col, a_col)
            tris.addVertices(idx, idx + 1, idx + 2)
            tris.addVertices(idx, idx + 2, idx + 3)
            idx += 4

        geom = Geom(vdata)
        geom.addPrimitive(tris)
        node = GeomNode('explored-cells-geom')
        node.addGeom(geom)
        self.explored_root.attachNewNode(node)

    def _build_path_visuals(self):
        self.path_root.node().removeAllChildren()
        if len(self.path) < 2:
            return

        points = [self.cell_pos(cell) for cell in self.path]
        dot_positions = sample_dotted_path(points, PATH_DOT_SPACING)
        dot_color = (0.03, 0.035, 0.045, 0.98)
        for x, y in dot_positions:
            dot = make_cylinder(self.path_root, 'path-dot', 0.072, 0.024, dot_color, segments=14)
            dot.setPos(x, y, 0.016)
        self.path_root.flattenStrong()

    def _planning_anchor_cell(self, from_motion):
        """Return safe start cell for mid-motion replanning so the robot never clips walls."""
        if from_motion and self.path and self.path_index < len(self.path):
            upcoming = self.path[self.path_index]
            if upcoming not in self.dynamic_walls and self.maze[upcoming[0]][upcoming[1]] == 0:
                rpos = self.robot.root.getPos()
                ux, uy = self.cell_pos(upcoming)
                if math.hypot(ux - rpos.x, uy - rpos.y) < 0.72:
                    return upcoming
        return self.robot_cell

    def plan_path(self, from_motion=False):
        anchor = self._planning_anchor_cell(from_motion)
        path, _, explored_order = run_search(
            self.algorithm, self.maze, anchor, self.goal, self.dynamic_walls
        )
        # If planning from upcoming cell mid-step, prepend current robot_cell only if distinct
        if path and anchor != self.robot_cell:
            self.path = [self.robot_cell] + path
            self.path_index = 1
        else:
            self.path = path
            self.path_index = 1 if len(self.path) > 1 else 0

        self.explored_cells = explored_order
        self._build_explored_visuals(explored_order)
        self._build_path_visuals()

        if not self.path:
            self.running = False
            self.paused = False
            self.hud.set_pause_label(False)
            self._sync_status('NO PATH FOUND')
        elif self.running and not self.paused:
            self._sync_status('NAVIGATING')
        elif self.paused:
            self._sync_status('PAUSED')
        else:
            self._sync_status('PATH PLANNED')


    def start_sim(self):
        if not self.path:
            self.plan_path()
        if not self.path:
            return
        if self.robot_cell == self.goal or self.path_index >= len(self.path):
            self.reset_sim()
        self.running = True
        self.paused = False
        self.hud.set_pause_label(False)
        self._sync_status('NAVIGATING')

    def pause_sim(self):
        if not self.running:
            return
        self.paused = not self.paused
        self.hud.set_pause_label(self.paused)
        self._sync_status('PAUSED' if self.paused else 'NAVIGATING')

    def reset_sim(self):
        self.running = False
        self.paused = False
        self.hud.set_pause_label(False)

        self._remove_all_dynamic_wall_nodes()
        self.dynamic_walls.clear()
        self.detected_obstacles.clear()

        self.robot_cell = self.start
        sx, sy = self.cell_pos(self.start)
        self.robot.set_pose(sx, sy, 0.0)

        self.plan_path()
        self._sync_status('READY')
        self._update_lidar()

    def _remove_all_dynamic_wall_nodes(self):
        for cell, node in list(self.wall_nodes.items()):
            node.removeNode()
            del self.wall_nodes[cell]
        self.dynamic_walls_root.node().removeAllChildren()

    def add_obstacle(self):
        # Never block start, goal, current robot cell, or immediate entry target
        protected = {self.start, self.goal, self.robot_cell}
        if self.path and self.path_index < len(self.path):
            protected.add(self.path[self.path_index])

        # Prefer placing ahead on the active route so replanning is visually demonstrated
        candidates = [
            p for p in self.path[max(1, self.path_index + 1):]
            if p not in protected and p not in self.dynamic_walls
        ]
        if not candidates:
            candidates = [
                (r, c)
                for r in range(1, self.rows - 1)
                for c in range(1, self.cols - 1)
                if self.maze[r][c] == 0 and (r, c) not in protected and (r, c) not in self.dynamic_walls
            ]
        if not candidates:
            return

        # Choose a cell a few steps ahead if possible
        cell = candidates[min(2, len(candidates) - 1)]
        self._spawn_dynamic_obstacle(cell)

        was_running = self.running
        self._sync_status('REPLANNING')
        self.plan_path(from_motion=was_running)
        if self.path and not self.running and self.robot_cell != self.goal:
            self.start_sim()
        self._update_lidar()

    def _spawn_dynamic_obstacle(self, cell):
        self.dynamic_walls.add(cell)
        x, y = self.cell_pos(cell)
        obs_group = self.dynamic_walls_root.attachNewNode(f'dynamic-obstacle-{cell}')
        obs_group.setPos(x, y, 0.0)
        body = make_box(
            obs_group,
            'obstacle-body',
            (0.46, 0.46, WALL_H * 0.5),
            color=(0.95, 0.90, 0.88, 1.0),
            texture=self.tex_hazard,
            uv_scale=(1.0, 1.0, 1.0),
        )
        body.setPos(0, 0, WALL_H * 0.5)
        cap = make_box(obs_group, 'obstacle-cap', (0.48, 0.48, 0.03), (0.85, 0.28, 0.22, 1.0))
        cap.setPos(0, 0, WALL_H + 0.025)
        self.wall_nodes[cell] = obs_group

        was_running = self.running
        self._sync_status('REPLANNING')
        self.plan_path(from_motion=was_running)
        if self.path and not self.running and self.robot_cell != self.goal:
            self.start_sim()
        self._update_lidar()

    def clear_obstacles(self):
        self._remove_all_dynamic_wall_nodes()
        self.dynamic_walls.clear()
        self.detected_obstacles.clear()
        self.plan_path(from_motion=self.running)
        self._update_lidar()

    # ------------------------------------------------------------------
    # Frame Update Loop
    # ------------------------------------------------------------------
    def update(self, task):
        dt = min(self._clock.getDt(), 0.05)

        # Gentle goal animation
        if hasattr(self, 'goal_beacon'):
            t = self._clock.getFrameTime()
            self.goal_beacon.setZ(0.06 * math.sin(t * 2.6))
            self.goal_ring.setScale(1.0 + 0.05 * math.sin(t * 3.2))

        linear_speed = 0.0
        angular_vel_deg = 0.0

        if self.running and not self.paused and self.path:
            if self.path_index < len(self.path):
                target = self.path[self.path_index]
                # Guard against an obstacle blocking the immediate target
                if target in self.dynamic_walls:
                                self.plan_path(from_motion=False)
                else:
                    tx, ty = self.cell_pos(target)
                    pos = self.robot.root.getPos()
                    dx, dy = tx - pos.x, ty - pos.y
                    dist = math.hypot(dx, dy)
                    step = self.speed * dt

                    if dist > 1e-5:
                        desired_heading = direction_to_heading_deg(dx, dy)
                        delta_h = shortest_angle_deg(desired_heading, self.robot.heading_deg)
                        max_turn = self.turn_speed_deg * dt
                        turn = max(-max_turn, min(max_turn, delta_h))
                        new_heading = self.robot.heading_deg + turn
                        angular_vel_deg = turn / max(dt, 1e-4)
                    else:
                        new_heading = self.robot.heading_deg

                    if dist <= step + 0.012:
                        self.robot_cell = target
                        self.robot.set_pose(tx, ty, new_heading)
                        self.path_index += 1
                        linear_speed = dist / max(dt, 1e-4)
                        if self.path_index >= len(self.path):
                            self.running = False
                            self.paused = False
                            self.hud.set_pause_label(False)
                            self._sync_status('MISSION COMPLETE')
                    else:
                        nx = pos.x + (dx / dist) * step
                        ny = pos.y + (dy / dist) * step
                        self.robot.set_pose(nx, ny, new_heading)
                        linear_speed = self.speed

    
        self.robot.animate(dt, linear_speed, angular_vel_deg)
        self._update_lidar()
        self._update_camera(dt)
        return task.cont


if __name__ == '__main__':
    app = MazeRobotApp()
    app.run()
