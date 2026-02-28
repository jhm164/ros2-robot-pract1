import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/sourabh/Documents/ros2-robot-pract1/diffbot_ws/install/diffbot_description'
