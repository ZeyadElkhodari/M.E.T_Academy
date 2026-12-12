"""Detailed procedural autonomous mobile robot (AMR) model and kinematics animation."""
import math
from panda3d.core import Vec3
from maze_robot.procedural_meshes import make_box, make_cylinder, make_sphere, make_torus


def shortest_angle_deg(target_deg, current_deg):
    """Return signed shortest angular delta in [-180, 180]."""
    return (target_deg - current_deg + 180.0) % 360.0 - 180.0


def direction_to_heading_deg(dx, dy):
    """Convert world XY travel vector into Panda3D Z-up heading for a +Y-forward robot."""
    return math.degrees(math.atan2(-dx, dy))


class AutonomousRobot:
    """Black-and-white industrial differential-drive robot with rotating wheels and LiDAR."""

    WHEEL_RADIUS = 0.115
    TRACK_HALF_WIDTH = 0.275
    LIDAR_LOCAL_Z = 0.505
    SCALE = 1.24

    def __init__(self, parent_np):
        self.root = parent_np.attachNewNode('robot-root')
        self.root.setScale(self.SCALE)
        self.heading_deg = 0.0
        self.left_wheels = []
        self.right_wheels = []
        self.lidar_turret = None
        self.led_bar = None
        self.rear_leds = []
        self._build_geometry()

    def _build_geometry(self):
        dark_chassis = (0.10, 0.11, 0.13, 1.0)
        mid_slate = (0.17, 0.19, 0.22, 1.0)
        bumper_black = (0.06, 0.065, 0.075, 1.0)
        shell_white = (0.93, 0.92, 0.89, 1.0)
        shell_deck = (0.85, 0.84, 0.81, 1.0)
        tire_rubber = (0.045, 0.048, 0.055, 1.0)
        alloy_rim = (0.64, 0.67, 0.72, 1.0)
        spoke_silver = (0.82, 0.85, 0.89, 1.0)

        # Lower matte-charcoal chassis & suspension frame
        make_box(self.root, 'lower-chassis', (0.24, 0.30, 0.065), dark_chassis).setPos(0, 0, 0.135)
        make_box(self.root, 'mid-skirt', (0.265, 0.315, 0.025), mid_slate).setPos(0, 0, 0.205)

        # Front & rear protective bumpers
        make_box(self.root, 'front-bumper', (0.255, 0.032, 0.045), bumper_black).setPos(0, 0.335, 0.14)
        make_box(self.root, 'rear-bumper', (0.245, 0.028, 0.040), bumper_black).setPos(0, -0.332, 0.14)

        # Sculpted two-tier white industrial upper cowling
        make_box(self.root, 'upper-shell-main', (0.26, 0.295, 0.085), shell_white).setPos(0, 0, 0.295)
        make_box(self.root, 'upper-shell-deck', (0.21, 0.23, 0.028), shell_deck).setPos(0, -0.015, 0.395)

        # Side sensor & ventilation trim panels
        for sx in (-1, 1):
            make_box(self.root, 'side-trim', (0.012, 0.20, 0.038), mid_slate).setPos(sx * 0.266, 0, 0.29)

        # Four differential wheels with rims, hubs, and rotating spokes
        for sx, wheel_list in ((-1, self.left_wheels), (1, self.right_wheels)):
            for sy in (-0.195, 0.195):
                pivot = self.root.attachNewNode('wheel-pivot')
                pivot.setPos(sx * self.TRACK_HALF_WIDTH, sy, self.WHEEL_RADIUS)

                tire = make_cylinder(pivot, 'rubber-tire', self.WHEEL_RADIUS, 0.088, tire_rubber, segments=28)
                tire.setHpr(0, 0, 90)

                rim = make_cylinder(pivot, 'alloy-rim', 0.066, 0.092, alloy_rim, segments=20)
                rim.setHpr(0, 0, 90)

                hub = make_cylinder(pivot, 'hub-cap', 0.028, 0.098, dark_chassis, segments=16)
                hub.setHpr(0, 0, 90)

                # Three radial spoke bars so wheel spin is unmistakably visible
                for angle in (0, 60, 120):
                    spoke = make_box(pivot, 'wheel-spoke', (0.048, 0.009, 0.056), spoke_silver)
                    spoke.setP(angle)
                wheel_list.append(pivot)

        # Stationary LiDAR base collar
        lidar_base = make_cylinder(self.root, 'lidar-collar', 0.132, 0.042, mid_slate, segments=32)
        lidar_base.setPos(0, -0.015, 0.435)

        # Rotating LiDAR turret assembly
        self.lidar_turret = self.root.attachNewNode('lidar-turret-pivot')
        self.lidar_turret.setPos(0, -0.015, self.LIDAR_LOCAL_Z)

        make_cylinder(self.lidar_turret, 'lidar-drum', 0.108, 0.128, bumper_black, segments=32)
        make_cylinder(self.lidar_turret, 'lidar-cap', 0.096, 0.024, (0.03, 0.035, 0.042, 1), segments=32).setPos(0, 0, 0.072)

        scan_ring = make_torus(self.lidar_turret, 'lidar-scan-ring', 0.110, 0.009, (0.32, 0.80, 1.0, 1.0), segments=32, sides=8)
        scan_ring.setPos(0, 0, 0.014)
        scan_ring.setLightOff()

        # Emitter lens window on front of turret to visualize rotation clearly
        emitter = make_box(self.lidar_turret, 'lidar-emitter-window', (0.026, 0.015, 0.022), (0.55, 0.92, 1.0, 1.0))
        emitter.setPos(0, 0.102, 0.012)
        emitter.setLightOff()

        # Front stereo perception visor, twin lenses, and status LED bar
        make_box(self.root, 'front-visor', (0.21, 0.016, 0.040), bumper_black).setPos(0, 0.30, 0.255)
        for lx in (-0.115, 0.115):
            lens_housing = make_cylinder(self.root, 'camera-ring', 0.024, 0.018, mid_slate, segments=16)
            lens_housing.setPos(lx, 0.308, 0.255)
            lens_housing.setHpr(0, 90, 0)
            lens_glass = make_sphere(self.root, 'camera-optic', 0.017, (0.14, 0.42, 0.56, 1.0), rings=8, segments=12)
            lens_glass.setPos(lx, 0.312, 0.255)

        self.led_bar = make_box(self.root, 'front-led-bar', (0.165, 0.010, 0.011), (0.45, 0.90, 1.0, 1.0))
        self.led_bar.setPos(0, 0.304, 0.325)
        self.led_bar.setLightOff()

        # Rear status tail LEDs
        self.rear_leds = []
        for rx in (-0.14, 0.14):
            tail = make_box(self.root, 'rear-led', (0.048, 0.010, 0.010), (0.95, 0.35, 0.32, 1.0))
            tail.setPos(rx, -0.302, 0.27)
            tail.setLightOff()
            self.rear_leds.append(tail)

    def set_pose(self, x, y, heading_deg=None):
        self.root.setPos(x, y, 0.0)
        if heading_deg is not None:
            self.heading_deg = heading_deg
            self.root.setH(heading_deg)

    def set_status_color(self, rgba, rear_rgba=None):
        if self.led_bar is not None:
            self.led_bar.setColor(*rgba)
        if rear_rgba is not None:
            for tail in self.rear_leds:
                tail.setColor(*rear_rgba)

    def animate(self, dt, linear_speed, angular_vel_deg=0.0, lidar_speed_deg=155.0):
        """Rotate LiDAR continuously and spin wheels proportionally to differential velocity."""
        if self.lidar_turret is not None:
            self.lidar_turret.setH((self.lidar_turret.getH() + dt * lidar_speed_deg) % 360.0)

        if abs(linear_speed) > 1e-4 or abs(angular_vel_deg) > 1e-2:
            omega_rad = math.radians(angular_vel_deg)
            world_wheel_r = self.WHEEL_RADIUS * self.SCALE
            world_track_half = self.TRACK_HALF_WIDTH * self.SCALE
            v_left = linear_speed - omega_rad * world_track_half
            v_right = linear_speed + omega_rad * world_track_half
            # +Y forward wheel rolls forward when pitching negatively around X
            delta_left_deg = -math.degrees((v_left * dt) / world_wheel_r)
            delta_right_deg = -math.degrees((v_right * dt) / world_wheel_r)
            for w in self.left_wheels:
                w.setP((w.getP() + delta_left_deg) % 360.0)
            for w in self.right_wheels:
                w.setP((w.getP() + delta_right_deg) % 360.0)

    def lidar_world_origin(self):
        pos = self.root.getPos()
        return pos + Vec3(0.0, 0.0, self.LIDAR_LOCAL_Z * self.SCALE)
