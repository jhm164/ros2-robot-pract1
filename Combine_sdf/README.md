# Combine_sdf — Gazebo world & SDF robot

This folder holds a **Gazebo Classic** world and an **SDF** robot model used with **ROS 2** (`gazebo_ros`).

---

## Files

| File / folder | Description |
|---------------|-------------|
| **`my_world.sdf`** | World: physics, sun, ground plane, test obstacle, **`<include>`** of `my_robot` |
| **`my_robot/model.sdf`** | Robot: `base_link`, drive wheels, passive casters, forward **ray** laser, **`libgazebo_ros_diff_drive.so`** |
| **`my_robot/model.config`** | Gazebo model metadata (name, SDF version, author) |

---

## Documentation (read these in order)

| Doc | What it covers |
|-----|----------------|
| **[SDF configuration guide](../docs/SDF_CONFIGURATION_GUIDE.md)** | **Complete SDF reference for this stack:** world vs model, links, joints, geometry, **sensors** (ray, camera, IMU, …), **plugins**, friction, ROS 2 integration |
| [Project documentation](../docs/PROJECT_DOCUMENTATION.md) | Build, run, test, obstacle stop, topics |
| [Gazebo SDF workflow](../docs/GAZEBO_SDF_WORKFLOW.md) | Project-specific fixes (diff drive, wheels, laser plane, casters, troubleshooting) |

---

## Quick start (world path)

Use an **absolute path** to `my_world.sdf` when launching (adjust to your machine):

```bash
source /opt/ros/humble/setup.bash
ros2 launch gazebo_ros gazebo.launch.py world:=/path/to/ros2-robot-pract1/Combine_sdf/my_world.sdf
```

The `<include><uri>` inside `my_world.sdf` must point to the **`my_robot`** directory on **your** filesystem (or use `GAZEBO_MODEL_PATH`).

---

## Related

- Root **[Readme.md](../Readme.md)** — quick install & teleop
- `docs/SDF_CONFIGURATION_GUIDE.md` — **full SDF & sensor guide**
