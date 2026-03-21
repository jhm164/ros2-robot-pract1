# Combine_sdf — custom Gazebo world + robot

| File / folder | Description |
|----------------|-------------|
| `my_world.sdf` | Gazebo world: ground, lighting, includes `my_robot` |
| `my_robot/model.sdf` | Robot: base, two wheels, `libgazebo_ros_diff_drive.so` |
| `my_robot/model.config` | Model metadata for Gazebo |

Full setup notes, `/cmd_vel` examples, and fixes we applied are in:

**[../docs/GAZEBO_SDF_WORKFLOW.md](../docs/GAZEBO_SDF_WORKFLOW.md)**
