# Gazebo SDF world & robot — documentation

This document describes the **Combine_sdf** setup: a custom Gazebo Classic world that includes a differential-drive robot controlled from ROS 2 via `/cmd_vel`.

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
- **Fix:** Rotate the wheel link so the cylinder’s axis matches the joint axis (axle along Y). We used **roll** ±π/2 (`±1.5707` rad) in the wheel `<pose>` (not pitch for the wrong plane). Adjust sign (`+` vs `-`) if the visual still looks wrong.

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

*Document generated for the ros2-robot-pract1 project — Combine_sdf + Gazebo 11 + ROS 2.*
