# Gazebo SDF world & robot — documentation

This document describes the **Combine_sdf** setup: a custom Gazebo Classic world that includes a differential-drive robot controlled from ROS 2 via `/cmd_vel`.

**For the full project guide** (layout, build, run & test commands, obstacle stop): see **[PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md)**.

**For general SDF configuration** (sensors, plugins, joints, geometry): see **[SDF_CONFIGURATION_GUIDE.md](SDF_CONFIGURATION_GUIDE.md)**.

---

## 1. Repository layout

| Path | Purpose |
|------|---------|
| `Combine_sdf/my_world.sdf` | World file: physics, sun, ground plane, and **include** of the robot model |
| `Combine_sdf/my_robot/model.sdf` | Robot model: base, two wheels, joints, **ROS 2 diff_drive plugin** |
| `Combine_sdf/my_robot/model.config` | Gazebo model metadata (name, SDF version, author) |
| `diffbot_ws/` | Separate ROS 2 workspace with URDF-based DiffBot (`sim.launch.py`, `diffbot.urdf`) |

The world file **includes** the robot by pointing at the model directory (see [§5](#5-world-file-and-include-paths)).

---

## 2. What we fixed / designed

### 2.1 Diff-drive plugin on the **robot**, not the ground

- **Wrong:** Putting `<plugin filename="libgazebo_ros_diff_drive.so">` (or `libgazebo_diff_drive.so`) on the **ground_plane** model. The ground has no wheel joints (`left_wheel_joint` / `right_wheel_joint`), so the plugin cannot drive anything.
- **Right:** Put the diff-drive plugin **inside the robot model** (`my_robot/model.sdf`), so it controls the two revolute joints on the wheels.

### 2.2 Use the **ROS 2** plugin library

- **`libgazebo_diff_drive.so`** — Gazebo-only; does **not** subscribe to ROS 2 `/cmd_vel`.
- **`libgazebo_ros_diff_drive.so`** — From `gazebo_ros`; subscribes to **`cmd_vel`** and publishes odometry on the configured topic (e.g. `odom`).

Joint names in the plugin must **exactly** match the joint names in `model.sdf`.

### 2.3 Run Gazebo **through ROS 2** for `/cmd_vel`

- Starting Gazebo with only `gazebo my_world.sdf` in a shell **without** ROS 2 may not connect plugins to your ROS 2 graph.
- Prefer launching with `gazebo_ros` so the ROS 2 node graph and plugins load correctly, for example:

  ```bash
  source /opt/ros/humble/setup.bash   # or your distro
  ros2 launch gazebo_ros gazebo.launch.py world:=/absolute/path/to/Combine_sdf/my_world.sdf
  ```

### 2.4 “Address already in use”

Gazebo’s master port is already taken by another `gzserver` / Gazebo instance.

```bash
killall gzserver gzclient
# if needed:
killall -9 gzserver gzclient gazebo
```

Then launch again.

### 2.5 Wheel geometry vs joint axis (“coin flipping”)

- In SDF, a **cylinder** is aligned with the link’s **local Z** (length along Z).
- The wheel joints use axis **`0 1 0`** (rotation around **Y** = axle along Y).
- If the cylinder is rotated with **pitch** 90° only, the cylinder axis can end up along **X**, so the wheel **looks** like a disc spinning on edge (“vertical coin”) while the joint still spins around Y.
- **Fix:** Rotate the wheel link so the cylinder’s axis matches the joint axis (axle along Y). Use **roll** π/2 (`1.5707 0 0`) so the cylinder maps to the **Y** axle (disc in the **XZ** plane, rolls along **+X**).

### 2.6 Pitch stability (laser “pointing at sky”, wheelie / coin-flip)

- A **two-wheel** diff drive has **no pitch stability**: the chassis can tip forward/back like a wheelie, so the laser plane tilts **upward** in Gazebo even if the scan is configured correctly.
- **Fix used in this project:** add **passive front + rear caster** spheres (`caster_front`, `caster_rear`) on **fixed** joints so there are **four** ground contacts (two drive wheels + two casters), keeping the body level.
- Optional: limit **`max_wheel_torque`** in `libgazebo_ros_diff_drive.so` to reduce violent acceleration.

### 2.7 Wheel height (physics “flipping” or sliding wrong)

- If wheel centers sit at the **same z** as the **base_link** center, wheels are **inside the body** or **not on the ground** → bad contacts, tumbling, or “coin-flip” motion.
- Place wheel link **pose z** so the tire contacts the floor (below the base), similar to URDF joint `origin xyz="0 ±0.15 -0.05"`. In this project we use **`z = -0.2`** in the model frame (with model lifted by `pose 0 0 0.3`) so the wheel bottom is near **z = 0** in the world.
- Optional: add **friction** (`<surface><friction><ode><mu>`) on wheel collisions for stable driving.

---

## 3. Differential drive vs car-like steering

This robot is **differential drive** (two driven wheels, no steering):

- **Forward / back:** same speed on both wheels → `Twist.linear.x`
- **Turn:** different wheel speeds → `Twist.angular.z` (yaw rate)

It is **not** Ackermann (car-like front steering). The plugin converts `linear.x` and `angular.z` into left/right wheel velocities using `wheel_separation` and `wheel_diameter` in the plugin block.

---

## 4. How to move the robot (ROS 2)

Use **`geometry_msgs/msg/Twist`** on `/cmd_vel`:

| Field | Typical use |
|-------|-------------|
| `linear.x` | Forward (+) / backward (−) m/s |
| `linear.y`, `linear.z` | Usually **0** for this plugin |
| `angular.z` | Turn left/right rad/s |
| `angular.x`, `angular.y` | Usually **0** |

**Example (forward):**

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}, angular: {z: 0.0}}"
```

**Example (turn in place):**

```bash
ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.0}, angular: {z: 0.3}}"
```

Using `linear.y` or `angular.x` instead of `linear.x` / `angular.z` will **not** move this robot as expected.

---

## 5. World file and include paths

`Combine_sdf/my_world.sdf` includes the robot with:

```xml
<include>
  <uri>/home/sourabh/Documents/ros2-robot-pract1/Combine_sdf/my_robot</uri>
  <pose>0 0 0 0 0 0</pose>
</include>
```

That path is **machine-specific**. If you move the project, update the `<uri>` or use a `file://` URI / environment variable pattern your team agrees on.

`model.config` points Gazebo to `model.sdf` inside `my_robot/`.

---

## 6. Plugin parameters (reference)

In `my_robot/model.sdf`, the diff-drive plugin typically includes:

- `left_joint` / `right_joint` — must match SDF joint names
- `wheel_separation` — distance between wheel contact points (m)
- `wheel_diameter` — **diameter** (not radius), consistent with cylinder radius in the model
- `command_topic` — e.g. `cmd_vel`
- `odometry_topic` — e.g. `odom`
- `publish_odom` / `publish_odom_tf` — enable odometry and TF if needed

---

## 7. Related: DiffBot URDF workspace

Under `diffbot_ws/src/diffbot_description/`:

- `urdf/diffbot.urdf` uses the same **`libgazebo_ros_diff_drive.so`** idea with `<gazebo>` tags.
- `launch/sim.launch.py` starts Gazebo with `libgazebo_ros_factory.so` and spawns the robot from URDF.

You can use **either** the SDF world + included model **or** the URDF launch flow; both are valid patterns once plugins and joint names match.

---

## 8. Quick checklist

- [ ] Gazebo launched with ROS 2 (`gazebo_ros` launch or equivalent).
- [ ] Only one Gazebo master running (no port conflict).
- [ ] Diff-drive plugin on **robot** model, `libgazebo_ros_diff_drive.so`.
- [ ] Joint names match wheel joints in SDF.
- [ ] `/cmd_vel` uses **`linear.x`** and **`angular.z`**.
- [ ] Wheel poses align cylinder axis with joint axis (no “coin flip”).

---

---

## 9. Obstacle detection & stop (laser + `obstacle_stop` node)

### Sensor in `model.sdf`

- A **`ray`** sensor is attached to **`base_link`**, slightly in front (`pose` ~`0.32 0 0`), narrow horizontal fan (~±0.35 rad). Base convention: **+X forward, +Z up** (same as `diff_drive`).
- Include a **`vertical`** block with **`samples` 1** and **`min_angle`/`max_angle` 0** so the scan stays in a **horizontal plane**. If you only define **`horizontal`**, Gazebo Classic can treat the pattern as a **vertical fan** (rays toward the sky in RViz).
- Plugin: **`libgazebo_ros_ray_sensor.so`** with **`sensor_msgs/LaserScan`** output and remapping to topic **`scan`** (see `<remapping>~/out:=scan</remapping>` in the model).

### Test obstacle in `my_world.sdf`

- A static red **`obstacle_box`** is placed at **`x = 3`** so you can drive toward it and verify stopping.

### ROS 2 package `obstacle_stop` (in `diffbot_ws`)

Build:

```bash
cd diffbot_ws
colcon build --packages-select obstacle_stop
source install/setup.bash
```

The node forwards **`cmd_vel_in` → `cmd_vel`**, but if the **minimum valid range** in the laser scan is below **`stop_distance`** (default **0.45 m**), it publishes **zero** velocity instead.

**Typical usage**

1. Start Gazebo with your world (laser publishing on `/scan`).
2. Run the safety node:
   ```bash
   ros2 launch obstacle_stop obstacle_stop.launch.py
   ```
3. Run teleop **remapped** so it does **not** bypass the filter:
   ```bash
   ros2 run teleop_twist_keyboard teleop_twist_keyboard --ros-args -r /cmd_vel:=/cmd_vel_in
   ```

Or publish manually to **`cmd_vel_in`**:

```bash
ros2 topic pub /cmd_vel_in geometry_msgs/msg/Twist "{linear: {x: 0.4}, angular: {z: 0.0}}"
```

**If `/scan` is missing**, run `ros2 topic list` and set the laser topic, e.g.:

```bash
ros2 run obstacle_stop obstacle_stop_node --ros-args -p scan_topic:=/your/laser/topic
```

---

*Document generated for the ros2-robot-pract1 project — Combine_sdf + Gazebo 11 + ROS 2.*
