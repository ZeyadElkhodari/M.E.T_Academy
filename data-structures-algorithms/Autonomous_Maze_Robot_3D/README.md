<div align="center">
  <img src="assets/maze-robot-banner.svg" alt="Autonomous Maze Robot 3D" width="100%">

  <p>
    <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python 3.10+">
    <img src="https://img.shields.io/badge/Engine-Panda3D-43D6C5" alt="Panda3D">
    <img src="https://img.shields.io/badge/Pathfinding-A*-9B8CFF" alt="A star pathfinding">
    <img src="https://img.shields.io/badge/Algorithms-Dijkstra%20%7C%20BFS-526B8A" alt="Dijkstra and BFS">
    <img src="https://img.shields.io/badge/Platform-Windows-172B43" alt="Windows">
  </p>

  **An interactive 3D simulation of an autonomous robot navigating procedurally generated mazes.**

  [Features](#-features) · [Algorithms](#-path-planning-algorithms) · [Installation](#-installation) · [Controls](#-control-panel) · [Project Structure](#-project-structure)
</div>

---

## 📌 Overview

**Autonomous Maze Robot 3D** is a Python and Panda3D desktop simulation focused on autonomous navigation, grid-based path planning, simulated LiDAR sensing, and dynamic obstacle avoidance.

The robot travels from a start cell to a goal through one of several generated maze layouts. Users can select a maze and pathfinding algorithm, control the simulation, change movement speed, and introduce obstacles while the robot is navigating. When an obstacle blocks the current route, the application calculates an alternative path.

## ✨ Features

| Feature | Description |
|---|---|
| 🤖 **3D Robot Model** | Procedurally built mobile robot with animated wheels and a rotating LiDAR unit. |
| 🧩 **Maze Generation** | Multiple distinct maze layouts with defined start and goal locations. |
| 🧭 **Path Planning** | A*, Dijkstra, and Breadth-First Search (BFS). |
| 📡 **Simulated LiDAR** | 360-degree virtual scan using 24 rays. |
| 🚧 **Dynamic Obstacles** | Add or clear obstacles while the simulation is running. |
| 🔁 **Route Replanning** | Recalculate a route when a dynamic obstacle blocks the current path. |
| 🎛️ **Unified Control Panel** | A single, streamlined interface for environment, algorithm, simulation, speed, obstacle, and camera controls. |
| 🎥 **Interactive Camera** | Orbit, pan, zoom, follow the robot, and restore the default view. |

## 🗺️ Navigation Pipeline

<img src="assets/navigation-flow.svg" alt="Maze generation, path planning, LiDAR sensing, obstacle detection, and route replanning" width="100%">

1. Generate the selected maze and define the start and goal cells.
2. Run the selected search algorithm to calculate a route.
3. Animate the robot as it follows the planned path.
4. Simulate LiDAR rays around the robot and detect nearby walls or obstacles.
5. Recalculate the route when a newly added obstacle blocks the current path.

## 🧠 Path Planning Algorithms

| Algorithm | Approach | Characteristics |
|---|---|---|
| **A\*** | Combines the known path cost with a heuristic estimate to the goal. | Goal-directed search; can explore fewer cells when the heuristic is suitable. |
| **Dijkstra** | Expands the unvisited cell with the lowest known path cost. | Finds an optimal path without using a goal heuristic. |
| **BFS** | Explores the grid one level at a time. | Finds shortest paths when every move has the same cost. |

All three algorithms operate on the maze grid and support blocked cells representing dynamic obstacles.

## 📡 Simulated LiDAR & Dynamic Obstacles

The virtual LiDAR performs a full 360-degree scan using **24 rays**, with a maximum range of **3.5 world units**. Ray intersections are evaluated against the maze grid using a 2D Digital Differential Analyzer (DDA) traversal.

Dynamic obstacles can be added from the control panel during navigation. If an obstacle intersects the active route, the blocked-cell set is updated and the selected pathfinding algorithm is run again to find an available route.

## 🎛️ Control Panel

The interface is intentionally consolidated into one panel. The separate secondary map display has been removed; maze selection remains available in the main panel. The panel avoids telemetry and decorative statistics so the essential controls remain easy to find.

| Control | Action |
|---|---|
| **Map selector** | Choose the maze layout. |
| **Algorithm selector** | Choose A*, Dijkstra, or BFS. |
| **Start** | Start the robot's navigation. |
| **Pause / Resume** | Pause or continue the current run. |
| **Reset** | Restore the simulation to its initial state. |
| **− / +** | Decrease or increase movement speed. |
| **Add Obstacle** | Place a dynamic obstacle in the maze. |
| **Clear Obstacles** | Remove all dynamic obstacles. |
| **Follow: On / Off** | Enable or disable the camera's robot-follow mode. |
| **Reset View** | Restore the default camera position and angle. |

### Camera Interaction

- **Left mouse drag:** Orbit around the scene.
- **Right or middle mouse drag:** Pan the camera.
- **Mouse wheel:** Zoom in or out.

Simulation actions are controlled through the on-screen panel; keyboard shortcuts for simulation actions are not used.

## 🛠️ Technology Stack

- **Python 3.10+** — application logic and simulation behavior.
- **Panda3D** — real-time 3D rendering, scene graph, and camera.
- **DirectGUI** — in-application control panel.
- **`heapq`** — priority queue operations used by pathfinding.
- **Procedural geometry** — robot components and environment objects generated in code.

## 🚀 Installation

### Requirements

- Windows 10 or Windows 11.
- Python 3.10 or later.
- Internet access for the initial dependency installation.

### Option 1: Run on Windows

1. Download or clone this repository.
2. Extract the project if downloaded as an archive.
3. Open the project directory.
4. Run `run.bat`.

The launcher installs the dependencies listed in `requirements.txt` and starts the simulation.

### Option 2: Run from a Terminal

```bash
python -m pip install -r requirements.txt
python main.py
```

## 📁 Project Structure

```text
Autonomous_Maze_Robot_3D/
├── assets/
│   ├── maze-robot-banner.svg
│   └── navigation-flow.svg
├── maze_robot/
│   ├── __init__.py
│   ├── algorithms.py
│   ├── hud.py
│   ├── maze.py
│   ├── procedural_meshes.py
│   └── robot_model.py
├── tests/
│   └── test_simulation.py
├── .gitignore
├── main.py
├── requirements.txt
├── run.bat
└── README.md
```

### Core Modules

| File | Responsibility |
|---|---|
| `main.py` | Application entry point, scene setup, robot motion, LiDAR, camera, and simulation lifecycle. |
| `maze_robot/algorithms.py` | A*, Dijkstra, BFS, and path reconstruction. |
| `maze_robot/maze.py` | Maze layouts, generation, and start/goal definitions. |
| `maze_robot/robot_model.py` | Robot geometry, pose, heading, and animation. |
| `maze_robot/procedural_meshes.py` | Procedural meshes, textures, and reusable geometry helpers. |
| `maze_robot/hud.py` | Main control panel, selectors, buttons, and simulation status. |
| `tests/test_simulation.py` | Maze generation, pathfinding, syntax, and structural tests. |

## 🧪 Tests

Run the test suite from the project directory:

```bash
python -m unittest discover -s tests -v
```

Tests that require Panda3D may be skipped in headless environments where the dependency is unavailable. A skipped test is not a passing runtime or visual test.

## ⚠️ Scope & Limitations

This repository is an **educational software simulation**, not a deployment-ready physical robot system.

- LiDAR is simulated in software; no physical sensor is connected.
- The project does not control real motors, encoders, or a microcontroller.
- No physical robot hardware or external robotics middleware is integrated.
- The navigation methods are classical search algorithms; the project does not implement machine learning or an AI inference service.
- Simulation behavior should not be interpreted as real-world field performance.

## 📄 License

No license has been specified yet. Add a license file before redistributing the project if you want to define permissions and usage terms.

---

<div align="center">
  <sub>Built with Python and Panda3D · Autonomous Maze Navigation Simulation</sub>
</div>
