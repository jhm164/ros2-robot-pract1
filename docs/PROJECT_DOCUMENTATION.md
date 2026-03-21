# ROS 2 Robot Practice — Project Documentation

This document is the **main reference** for the *ros2-robot-pract1* repository: what it contains, how to build it, and how to run tests. Deep technical notes on SDF, plugins, and debugging live in **[GAZEBO_SDF_WORKFLOW.md](GAZEBO_SDF_WORKFLOW.md)**.

---

## 1. Project overview

| Item | Description |
|------|-------------|
| **Goal** | Simulate a **differential-drive** mobile robot in **Gazebo Classic** and control it from **ROS 2 Humble** using **`/cmd_vel`**. |
| **Extensions** | Forward **2D laser** (`LaserScan`), optional **obstacle stop** node, test **obstacle** in the world. |
| **Stacks** | ROS 2 Humble, Gazebo 11, `gazebo_ros`, Python (`rclpy`) for `obstacle_stop`. |

The project has **two** simulation paths:

1. **`Combine_sdf/`** — Custom **SDF** world + included robot model (what this doc emphasizes for “full stack” testing).
2. **`diffbot_ws/`** — **URDF**-based DiffBot (`diffbot_description`, `sim.launch.py`) for the classic colcon workflow.

---

## 2. Repository layout

```
ros2-robot-pract1/
├── Readme.md                 # Quick start & links
├── docs/
│   ├── PROJECT_DOCUMENTATION.md   # This file
│   └── GAZEBO_SDF_WORKFLOW.md     # SDF/plugin troubleshooting & details
├── Combine_sdf/
│   ├── README.md
│   ├── my_world.sdf          # World: ground, sun, obstacle box, robot include
│   └── my_robot/
│       ├── model.config
│       └── model.sdf         # Robot: base, wheels, casters, laser, diff_drive plugin
└── diffbot_ws/               # ROS 2 workspace (colcon)
    └── src/
        ├── diffbot_description/   # URDF, sim.launch.py
        └── obstacle_stop/         # Python node: laser + cmd_vel gating
```

---

## 3. Features (Combine_sdf robot)

| Feature | Where | Notes |
|--------|--------|--------|
| Differential drive | `my_robot/model.sdf` | Plugin `libgazebo_ros_diff_drive.so`, joints `left_wheel_joint` / `right_wheel_joint` |
| Velocity interface | ROS topic | `/cmd_vel` (`geometry_msgs/msg/Twist`: use **`linear.x`**, **`angular.z`**) |
| Odometry | Plugin | Topic `odom` (if enabled in plugin) |
| Forward laser | `base_link` | `ray` sensor + `libgazebo_ros_ray_sensor.so` → `sensor_msgs/LaserScan` (often `scan`) |
| Obstacle stop | `obstacle_stop` package | Reads `scan`, forwards `cmd_vel_in` → `cmd_vel` unless too close |
| Stability | `model.sdf` | Front/rear **caster** spheres + wheel placement + optional `max_wheel_torque` |
| Test wall | `my_world.sdf` | Static box `obstacle_box` near **x = 3** |

---

## 4. Prerequisites

- **Ubuntu 22.04** (typical for ROS 2 Humble)
- **ROS 2 Humble** — [Install](https://docs.ros.org/en/humble/Installation.html)
- **Gazebo Classic 11** + **`ros-humble-gazebo-ros`** (and related)
- **Teleop** (optional):

  ```bash
  sudo apt install ros-humble-teleop-twist-keyboard
  ```

---

## 5. Build the workspace

From the repository root:

```bash
cd diffbot_ws
colcon build
source install/setup.bash
```

Build only the obstacle package:

```bash
colcon build --packages-select obstacle_stop
source install/setup.bash
```

Add to `~/.bashrc` if you use this workspace often:

```bash
source /opt/ros/humble/setup.bash
source /path/to/ros2-robot-pract1/diffbot_ws/install/setup.bash
```

---

## 6. Running the simulation (SDF world)

### 6.1 Start Gazebo with the custom world

**Always source ROS 2 first.** Use an **absolute path** to the world file:

```bash
source /opt/ros/humble/setup.bash
ros2 launch gazebo_ros gazebo.launch.py world:=/home/sourabh/Documents/ros2-robot-pract1/Combine_sdf/my_world.sdf
```

Adjust the path if your clone lives elsewhere.

### 6.2 If you see “Address already in use”

Another Gazebo process is still running:

```bash
killall gzserver gzclient
# if needed:
killall -9 gzserver gzclient gazebo
```

Then launch again.

---

## 7. Testing the robot

### 7.1 Direct driving (no obstacle filter)

Teleop publishes straight to **`/cmd_vel`**:

```bash
source /opt/ros/humble/setup.bash
source /path/to/diffbot_ws/install/setup.bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard
```

| Key | Action |
|-----|--------|
| `i` | Forward |
| `,` | Backward |
| `j` / `l` | Turn left / right |
| `k` | Stop |

One-shot command:

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.3}, angular: {z: 0.0}}"
```

### 7.2 Obstacle-aware driving (recommended for laser + stop)

**Terminal 1:** Gazebo (section 6.1).

**Terminal 2:** Safety node:

```bash
source /opt/ros/humble/setup.bash
source /path/to/diffbot_ws/install/setup.bash
ros2 launch obstacle_stop obstacle_stop.launch.py
```

**Terminal 3:** Teleop must send commands to **`cmd_vel_in`** (the node republishes to **`cmd_vel`**):

```bash
ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r /cmd_vel:=/cmd_vel_in
```

Manual test toward the wall:

```bash
ros2 topic pub /cmd_vel_in geometry_msgs/msg/Twist "{linear: {x: 0.25}, angular: {z: 0.0}}"
```

Default stop distance is **0.45 m** (parameter `stop_distance` on the node). Tune with:

```bash
ros2 param set /obstacle_stop stop_distance 0.6
```

### 7.3 Useful topics

```bash
ros2 topic list
ros2 topic echo /scan --once
ros2 topic echo /cmd_vel
```

If **`/scan`** is missing, list topics and set the laser topic on the node:

```bash
ros2 run obstacle_stop obstacle_stop_node --ros-args -p scan_topic:=/your/laser/topic
```

---

## 8. URDF-based DiffBot (alternative)

Inside `diffbot_ws`, the **`diffbot_description`** package provides **`sim.launch.py`** and **`diffbot.urdf`** with the same diff-drive plugin idea.

```bash
cd diffbot_ws
source install/setup.bash
ros2 launch diffbot_description sim.launch.py
```

See `Readme.md` for the short version. Use **either** the SDF world + include **or** this launch flow; both are valid.

---

## 9. World file paths

`Combine_sdf/my_world.sdf` includes the robot with a **machine-specific** `<uri>`:

```xml
<uri>/home/sourabh/Documents/ros2-robot-pract1/Combine_sdf/my_robot</uri>
```

If you move the project, update this URI or adopt a shared convention (e.g. `$GAZEBO_MODEL_PATH` and model name only).

---

## 10. Related documents

| Document | Content |
|----------|---------|
| [SDF_CONFIGURATION_GUIDE.md](SDF_CONFIGURATION_GUIDE.md) | **Full SDF reference:** world/model, links, joints, geometry, **sensors** (ray, camera, IMU, …), `gazebo_ros` plugins |
| [GAZEBO_SDF_WORKFLOW.md](GAZEBO_SDF_WORKFLOW.md) | Project-specific fixes (diff drive, wheels, laser, casters, troubleshooting) |
| [Combine_sdf/README.md](../Combine_sdf/README.md) | `Combine_sdf` folder + doc index |
| [Readme.md](../Readme.md) | Quick install, teleop, debugging one-liners |

---

## 11. Summary checklist before reporting issues

- [ ] Sourced **`/opt/ros/humble/setup.bash`**
- [ ] Sourced **`diffbot_ws/install/setup.bash`** when using `obstacle_stop`
- [ ] Gazebo launched with **`gazebo_ros`** and correct **world** path
- [ ] Only one Gazebo master running (no port conflict)
- [ ] For obstacle stop: teleop remapped to **`cmd_vel_in`**, not **`cmd_vel`**
- [ ] Velocity uses **`linear.x`** (forward), not `linear.y`

---

*Last updated to match the Combine_sdf + ROS 2 Humble + Gazebo 11 workflow.*
