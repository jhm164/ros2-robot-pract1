# SDF configuration guide (Gazebo Classic + ROS 2)

This document explains **SDFormat (SDF)** as used with **Gazebo Classic** (e.g. Gazebo 11) and **ROS 2** (`gazebo_ros`). It complements the project-specific notes in [GAZEBO_SDF_WORKFLOW.md](GAZEBO_SDF_WORKFLOW.md) and the runbook in [PROJECT_DOCUMENTATION.md](PROJECT_DOCUMENTATION.md).

**Scope:** Gazebo **Classic** XML sensors and `libgazebo_ros_*.so` plugins. **Gazebo Sim / Ignition / gz** uses different plugin names and often different XML — see the official migration guides if you move to newer simulators.

---

## 1. What is SDF?

- **SDF** is an XML format describing **worlds**, **models** (robots, objects), **links**, **joints**, **sensors**, and **plugins**.
- Gazebo loads `.sdf` files to spawn **physics**, **rendering**, and **plugins** (including bridges to ROS 2).
- Version matters: this project uses **`sdf version="1.7"`** (see `Combine_sdf/my_robot/model.sdf`).

---

## 2. Top-level structure

| File | Root element | Typical use |
|------|----------------|-------------|
| **World** | `<sdf><world>` | One simulation environment: lights, physics, ground, included models |
| **Model** | `<sdf><model>` | One robot or object: links, joints, plugins |

A **world** file often **includes** a **model** via `<include><uri>...</uri></include>` (see `Combine_sdf/my_world.sdf`).

---

## 3. World: common elements

| Element | Purpose |
|---------|---------|
| `<physics>` | Engine (e.g. ODE), gravity, timestep |
| `<light>` | Sun, point lights |
| `<model>` | Inline model **or** use `<include>` for external models |
| `<include>` | Pull in a model by **file URI** or **model://** name |

**Includes:**  
`<uri>` can be a **directory** containing `model.config` + `model.sdf`, or a path to a `.sdf` file. **Portable setups** use `GAZEBO_MODEL_PATH` and short names instead of hard-coded `/home/...` paths.

---

## 4. Model: common elements

| Element | Purpose |
|---------|---------|
| `<pose>` | Model pose in **world** (or parent): `x y z roll pitch yaw` (radians) |
| `<link>` | Rigid body: visuals, collisions, inertia, **sensors** |
| `<joint>` | Connects two links (revolute, fixed, prismatic, …) |
| `<plugin>` | Loads a `.so` library (Gazebo or `gazebo_ros`) |

---

## 5. Links: `<link>`

Each link usually has:

| Sub-element | Purpose |
|-------------|---------|
| `<pose>` | Link frame relative to **model** (in SDF 1.7, links are typically placed in **model** frame) |
| `<inertial>` | Mass, inertia tensor, optional `<pose>` for COM offset |
| `<collision>` | Physics shape used by ODE/Bullet |
| `<visual>` | Rendering only |
| `<sensor>` | Logical sensor attached to this link (ray, camera, IMU, …) |

**Collision vs visual:** can differ (simple collision mesh, detailed visual).

**Nested `<pose>`** inside `collision` / `visual` / `inertial` offsets geometry **within** the link frame (useful for wheels: rotate cylinder without rotating the whole link).

---

## 6. Geometry primitives (SDF)

| Tag | Parameters | Notes |
|-----|------------|--------|
| `<box>` | `<size>x y z</size>` | Axis-aligned box |
| `<cylinder>` | `<radius>`, `<length>` | **Length along local +Z** (rotate link/pose to align axle) |
| `<sphere>` | `<radius>` | |
| `<plane>` | `<normal>`, `<size>` | Infinite ground often uses `normal` 0 0 1 |
| `<mesh>` | `<uri>`, `<scale>` | Collada / STL, heavier |

---

## 7. Surfaces & friction

Inside `<collision>`:

```xml
<surface>
  <friction>
    <ode>
      <mu>1.0</mu>
      <mu2>1.0</mu2>
    </ode>
  </friction>
</surface>
```

`mu` / `mu2` affect **sliding**; low values on passive casters reduce “fighting” the main wheels.

---

## 8. Joints: types (common)

| `type` | Typical use |
|--------|-------------|
| `fixed` | No motion (caster body, rigid mount) |
| `revolute` | One rotation axis with limits |
| `continuous` | Revolute without limits (often wheels in URDF; in SDF you may still use `revolute` with large limits) |
| `prismatic` | Sliding along an axis |
| `ball` | Ball joint (rare in simple robots) |

**`<axis><xyz>`** is in parent link frame (convention; verify in your Gazebo version).

---

## 9. Sensors in Gazebo Classic (`<sensor>`)

Sensors are declared **inside a `<link>`**. They have a **`<pose>`** and a **`type`**. Many need a **`<plugin>`** to publish data to ROS 2.

### 9.1 Native Gazebo types (sensor `type` attribute)

| `type` | Description | ROS 2 bridge |
|--------|-------------|----------------|
| **`ray`** | Ray casting (lidar / lidar-like scan) | Often `libgazebo_ros_ray_sensor.so` → `LaserScan` / `PointCloud2` |
| **`gpu_ray`** | GPU-accelerated ray (similar) | GPU variant; may need different plugin |
| **`camera`** | RGB camera | `libgazebo_ros_camera.so` → `Image` |
| **`depth_camera`** | Depth / RGB-D | `libgazebo_ros_*` depth plugins (package version dependent) |
| **`imu`** | Inertial measurement | `libgazebo_ros_imu_sensor.so` → `Imu` |
| **`contact`** | Contact / touch | `libgazebo_ros_bumper.so` or contact plugin → `ContactsState` / custom |
| **`gps`** | Global position | `libgazebo_ros_gps_sensor.so` → `NavSatFix` |
| **`magnetometer`** | Magnetic field | `libgazebo_ros_magnetic_sensor.so` (if available) |
| **`altimeter`** | Altitude | Less common |
| **`sonar`** | Sonar-style | Often modeled with `ray` or custom plugin |
| **`logical_camera`** | Detect models in frame | Gazebo-specific |
| **`force_torque`** | Wrench at joint | `libgazebo_ros_ft_sensor.so` |

**Note:** Exact **`filename="libgazebo_ros_*.so"`** names ship with **`ros-<distro>-gazebo-ros`** (and related packages). Use:

```bash
ls /opt/ros/$ROS_DISTRO/lib/libgazebo_ros*.so
```

to list available plugins on your machine.

### 9.2 Ray / laser (`type="ray"`)

- Define `<ray><scan><horizontal>` … `</horizontal>` and optional `<vertical>` for 3D or to lock a **2D plane**.
- For a **flat horizontal** laser scan in Classic, **also** use a **vertical** block with **`samples` 1** and **`min_angle`/`max_angle` 0** so the scan does not become a vertical fan (see project `model.sdf`).
- Set `<range><min>`, `<max>` in meters.

**ROS 2 plugin** (example pattern):

- `libgazebo_ros_ray_sensor.so`
- `<output_type>sensor_msgs/LaserScan</output_type>`
- `<frame_name>` for TF / message frame_id
- `<ros><remapping>~/out:=scan</remapping></ros>` (topic names vary)

---

## 10. Plugins: categories

### 10.1 `gazebo_ros` (ROS 2 bridge)

Loaded with:

```xml
<plugin name="..." filename="libgazebo_ros_SOMETHING.so">
  <ros>
    <namespace>/</namespace>
  </ros>
  <!-- plugin-specific tags -->
</plugin>
```

**Common plugins:**

| Filename | Role |
|----------|------|
| `libgazebo_ros_factory.so` | Spawn/delete models from ROS |
| `libgazebo_ros_diff_drive.so` | Differential drive: `cmd_vel` → wheel joints |
| `libgazebo_ros_ray_sensor.so` | Ray sensor → `LaserScan` / `PointCloud2` |
| `libgazebo_ros_camera.so` | Camera → `Image` + `CameraInfo` |
| `libgazebo_ros_p3d.so` | Ground truth pose |
| `libgazebo_ros_imu_sensor.so` | IMU → `Imu` |
| `libgazebo_ros_joint_state_publisher.so` | Joint states |

**Without** `gazebo_ros` plugins, Gazebo still runs, but **no ROS 2 topics** for that sensor/actuator.

### 10.2 Gazebo-only (no ROS)

Example: `libgazebo_diff_drive.so` — **not** the same as `libgazebo_ros_diff_drive.so`; it does **not** subscribe to ROS 2 `/cmd_vel`.

---

## 11. Model metadata: `model.config`

A **folder** that Gazebo treats as a **model** should contain:

- **`model.config`** — name, author, which SDF file to load
- **`model.sdf`** (or `model.sdf`) — actual model

This is how `<include><uri>path/to/my_robot</uri></include>` resolves.

---

## 12. Coordinate conventions (typical mobile robot)

- **`base_link`:** **+X** forward, **+Y** left, **+Z** up (common in ROS).
- **Twist / `cmd_vel`:** forward **`linear.x`**, turn **`angular.z`**.
- **Cylinder wheels:** default length along **+Z**; use **roll** on the **collision/visual** pose or the link so the **axle** matches the **joint axis**.

---

## 13. Checklist for a new sensor in SDF

1. Attach **`<sensor>`** to the correct **`<link>`** with correct **`<pose>`** (position + orientation).
2. Set **`update_rate`**, **`range`** or camera parameters.
3. Add **`libgazebo_ros_*.so`** with **`output_type`** and **`frame_name`** where needed.
4. Run **`ros2 topic list`** and **`ros2 topic echo`** to verify topics.
5. In RViz, set **Fixed Frame** (often `odom` or `map`) and add **LaserScan** / **Image** display.

---

## 14. References (official)

- [SDFormat specification](http://sdformat.org/) — elements and tags  
- [Gazebo Classic tutorials](https://classic.gazebosim.org/tutorials) — sensors, plugins  
- [gazebo_ros_pkgs](https://github.com/ros-simulation/gazebo_ros_pkgs) — ROS 2 plugin behavior and parameters  
- ROS 2 docs: `gazebo_ros` package for your distro (`ros2 pkg prefix gazebo_ros`)

---

## 15. Where this project uses SDF

| File | Contents |
|------|----------|
| `Combine_sdf/my_world.sdf` | World + light + ground + obstacle + include robot |
| `Combine_sdf/my_robot/model.sdf` | Links, wheels, casters, laser, diff_drive plugin |
| `Combine_sdf/my_robot/model.config` | Model name and SDF version |

---

*This guide is educational reference material; always verify plugin names and tags against your installed `gazebo_ros` and Gazebo version.*
