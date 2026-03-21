# ROS2 Humble + Gazebo 11 DiffBot Simulation

This project contains a simple differential drive robot (DiffBot)
simulation using ROS2 Humble and Gazebo 11.

**Project documentation (main guide):** [docs/PROJECT_DOCUMENTATION.md](docs/PROJECT_DOCUMENTATION.md) — repository layout, features, build, run & test procedures, obstacle stop, topic notes.

**SDF configuration (sensors, plugins, joints, geometry):** [docs/SDF_CONFIGURATION_GUIDE.md](docs/SDF_CONFIGURATION_GUIDE.md)

**SDF / Gazebo project notes (fixes & troubleshooting):** [docs/GAZEBO_SDF_WORKFLOW.md](docs/GAZEBO_SDF_WORKFLOW.md)

------------------------------------------------------------------------

## 📦 Requirements

-   Ubuntu 22.04
-   ROS2 Humble
-   Gazebo 11
-   teleop_twist_keyboard

Install teleop if needed:

    sudo apt install ros-humble-teleop-twist-keyboard

------------------------------------------------------------------------

## 🚀 Build Workspace

    cd diffbot_ws
    colcon build
    source install/setup.bash

------------------------------------------------------------------------

## ▶️ Launch Simulation

    ros2 launch diffbot_description sim.launch.py

If you see: "Address already in use"

Kill Gazebo processes:

    killall -9 gzserver gzclient gazebo

------------------------------------------------------------------------

## 🎮 Move the Robot

Run keyboard teleop:

    ros2 run teleop_twist_keyboard teleop_twist_keyboard

Controls: - i → Forward - , → Backward - j → Rotate Left - l → Rotate
Right - k → Stop

------------------------------------------------------------------------

## 🔍 Debugging

Check available topics:

    ros2 topic list

Check velocity commands:

    ros2 topic echo /cmd_vel

Manual velocity test:

    ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.5}, angular: {z: 0.0}}"

------------------------------------------------------------------------

## ⚙️ Important

Ensure your URDF contains the diff drive plugin:

libgazebo_ros_diff_drive.so

Joint names in the plugin must exactly match your wheel joint names in
URDF.

------------------------------------------------------------------------

Happy Simulating 🚀