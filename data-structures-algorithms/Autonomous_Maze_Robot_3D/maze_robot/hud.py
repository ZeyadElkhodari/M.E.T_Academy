"""Minimal, readable control panel for the Panda3D maze simulation."""
from direct.gui.DirectGui import DGG, DirectButton, DirectFrame, DirectLabel, DirectOptionMenu
from panda3d.core import TextNode
from maze_robot.maze import MAP_NAMES

PANEL = (0.035, 0.055, 0.090, 0.98)
SURFACE = (0.075, 0.105, 0.155, 1.0)
SURFACE_HOVER = (0.115, 0.155, 0.220, 1.0)
BORDER = (0.20, 0.27, 0.36, 1.0)
TEXT = (0.96, 0.97, 1.0, 1.0)
MUTED = (0.70, 0.76, 0.84, 1.0)
ACCENT = (0.30, 0.78, 0.88, 1.0)
GREEN = (0.18, 0.66, 0.48, 1.0)
RED = (0.62, 0.25, 0.30, 1.0)


STATUS_STYLES = {
    'READY': ('READY', GREEN), 'PATH PLANNED': ('PATH PLANNED', GREEN),
    'NAVIGATING': ('NAVIGATING', ACCENT),
    'REPLANNING': ('REPLANNING ROUTE', (0.94, 0.68, 0.25, 1.0)),
    'PAUSED': ('PAUSED', (0.94, 0.68, 0.25, 1.0)),
    'MISSION COMPLETE': ('MISSION COMPLETE', GREEN),
    'NO PATH FOUND': ('NO PATH FOUND', (0.95, 0.36, 0.36, 1.0)),
}


class SimulationHUD:
    """Compact left-side panel containing only essential user controls."""
    PANEL_HALF_W = 0.285
    PANEL_HALF_H = 0.795

    def __init__(self, app):
        self.app = app
        self.root = app.aspect2d.attachNewNode('simulation-hud-root')
        self.visible = True
        self._build()

    def _build(self):
        w, h = self.PANEL_HALF_W, self.PANEL_HALF_H
        DirectFrame(parent=self.root, frameColor=BORDER,
                    frameSize=(-w - 0.006, w + 0.006, -h - 0.006, h + 0.006))
        DirectFrame(parent=self.root, frameColor=PANEL, frameSize=(-w, w, -h, h))
        DirectFrame(parent=self.root, frameColor=ACCENT,
                    frameSize=(-w, w, -0.005, 0.005), pos=(0, 0, h - 0.005))

        self._label('MAZE ROBOT', -0.245, 0.700, 0.030, TEXT)
        self._label('3D SIMULATION', -0.245, 0.650, 0.018, ACCENT)
        DirectFrame(parent=self.root, frameColor=SURFACE,
                    frameSize=(-0.245, 0.245, -0.043, 0.043), pos=(0, 0, 0.535))
        self.status = self._label('READY', 0, 0.525, 0.021, GREEN, TextNode.ACenter)

        self._section('MAP SELECTION', 0.405)
        self.map_menu = self._option_menu(MAP_NAMES, MAP_NAMES[0], self.app.select_map,
                                          (0, 0, 0.315))
        self._section('PATHFINDING ALGORITHM', 0.175)
        self.alg_menu = self._option_menu(['A*', 'Dijkstra', 'BFS'], 'A*',
                                          self.app.select_algorithm, (0, 0, 0.085))

        self._section('SIMULATION', -0.055)
        self.btn_start = self._button('START', -0.165, -0.155, self.app.start_sim,
                                      GREEN, width=0.073)
        self.btn_pause = self._button('PAUSE', 0, -0.155, self.app.pause_sim,
                                      SURFACE_HOVER, width=0.073)
        self.btn_reset = self._button('RESET', 0.165, -0.155, self.app.reset_sim,
                                      RED, width=0.073)

        self._label('MOVEMENT SPEED', -0.245, -0.270, 0.017, MUTED)
        self.btn_slower = self._button('−', -0.185, -0.345, self.app.decrease_speed,
                                       SURFACE_HOVER, width=0.050, height=0.043,
                                       text_scale=0.026)
        self.speed_label = self._label('2.4 m/s', 0, -0.354, 0.022, TEXT, TextNode.ACenter)
        self.btn_faster = self._button('+', 0.185, -0.345, self.app.increase_speed,
                                       SURFACE_HOVER, width=0.050, height=0.043,
                                       text_scale=0.026)

        self._section('OBSTACLES', -0.465)
        self.btn_add_obs = self._button('ADD OBSTACLE', 0, -0.555,
                                        self.app.add_obstacle, ACCENT,
                                        width=0.235, text_scale=0.018)
        self.btn_clear_obs = self._button('CLEAR OBSTACLES', 0, -0.655,
                                          self.app.clear_obstacles, SURFACE_HOVER,
                                          width=0.235, text_scale=0.018)
        self.btn_follow = self._button('FOLLOW: OFF', -0.122, -0.735,
                                       self.app.toggle_follow_camera, SURFACE,
                                       width=0.115, text_scale=0.016)
        self.btn_reset_cam = self._button('RESET VIEW', 0.122, -0.735,
                                          self.app.reset_camera_view, SURFACE,
                                          width=0.115, text_scale=0.016)

        self.toggle_btn = DirectButton(parent=self.app.aspect2d, text='≡',
                                       text_scale=0.040, text_fg=TEXT, frameColor=PANEL,
                                       frameSize=(-0.055, 0.055, -0.048, 0.048),
                                       pos=(-1.5, 0, 0.89), command=self.toggle,
                                       relief=DGG.FLAT)

    def _label(self, text, x, z, scale, color, align=TextNode.ALeft):
        return DirectLabel(parent=self.root, text=text, text_fg=color,
                           text_scale=scale, text_align=align,
                           frameColor=(0, 0, 0, 0), pos=(x, 0, z))

    def _section(self, text, z):
        self._label(text, -0.245, z, 0.017, MUTED)
        DirectFrame(parent=self.root, frameColor=BORDER,
                    frameSize=(-0.245, 0.245, -0.001, 0.001),
                    pos=(0, 0, z - 0.025))

    def _option_menu(self, items, selected, command, position):
        return DirectOptionMenu(parent=self.root, text=selected, scale=0.032,
                                items=items, initialitem=0, command=command,
                                pos=position, frameColor=SURFACE, text_fg=TEXT,
                                highlightColor=ACCENT, popupMarker_frameColor=ACCENT,
                                item_frameColor=SURFACE, item_text_fg=TEXT,
                                popupMenu_frameColor=PANEL, relief=DGG.FLAT)

    def _button(self, label, x, z, command, color, width=0.23,
                height=0.040, text_scale=0.018):
        return DirectButton(parent=self.root, text=label, text_scale=text_scale,
                            text_fg=TEXT, frameColor=color,
                            frameSize=(-width, width, -height, height),
                            pos=(x, 0, z), command=command, relief=DGG.FLAT,
                            pressEffect=1, rolloverSound=None, clickSound=None)

    def position(self, aspect):
        aspect = max(1.0, aspect)
        self.root.setPos(-aspect + 0.32, 0, 0.0)
        self.toggle_btn.setPos(-aspect + 0.085, 0, 0.90)

    def toggle(self):
        self.visible = not self.visible
        self.root.show() if self.visible else self.root.hide()

    def set_status(self, state_key):
        text, color = STATUS_STYLES.get(state_key, (state_key, TEXT))
        self.status['text'] = text
        self.status['text_fg'] = color

    def set_map(self, map_name):
        try:
            index = MAP_NAMES.index(map_name)
            if self.map_menu.selectedIndex != index:
                self.map_menu.set(index, fCommand=0)
        except ValueError:
            pass

    def set_algorithm(self, algorithm):
        try:
            index = ['A*', 'Dijkstra', 'BFS'].index(algorithm)
            if self.alg_menu.selectedIndex != index:
                self.alg_menu.set(index, fCommand=0)
        except ValueError:
            pass

    def set_speed(self, speed):
        self.speed_label['text'] = f'{speed:.1f} m/s'

    def set_pause_label(self, paused):
        self.btn_pause['text'] = 'RESUME' if paused else 'PAUSE'

    def set_follow_label(self, following):
        self.btn_follow['text'] = 'FOLLOW: ON' if following else 'FOLLOW: OFF'
        self.btn_follow['frameColor'] = ACCENT if following else SURFACE

    def is_pointer_over_hud(self, aspect_x, aspect_z):
        if not self.visible:
            return False
        pos = self.root.getPos()
        return (pos.x - self.PANEL_HALF_W - 0.02 <= aspect_x <= pos.x + self.PANEL_HALF_W + 0.02
                and pos.z - self.PANEL_HALF_H - 0.02 <= aspect_z <= pos.z + self.PANEL_HALF_H + 0.02)
