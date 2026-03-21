# Combine_sdf — custom Gazebo world + robot

| File / folder | Description |
|----------------|-------------|
| `my_world.sdf` | Gazebo world: ground, lighting, includes `my_robot` |
| `my_robot/model.sdf` | Robot: base, two wheels, `libgazebo_ros_diff_drive.so` |
| `my_robot/model.config` | Model metadata for Gazebo |

**Main project guide (build, run, test, obstacle stop):**  
[../docs/PROJECT_DOCUMENTATION.md](../docs/PROJECT_DOCUMENTATION.md)

**SDF / plugin / troubleshooting details:**  
[../docs/GAZEBO_SDF_WORKFLOW.md](../docs/GAZEBO_SDF_WORKFLOW.md)
