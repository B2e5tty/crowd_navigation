import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch_ros.actions import Node
from launch.actions import TimerAction

def generate_launch_description():
    # Include the robot_state_publisher launch file, provided by our own package. Force sim time to be enabled
    package_name='crowd_navigation'

    rsp = IncludeLaunchDescription(
                PythonLaunchDescriptionSource([os.path.join(
                    get_package_share_directory(package_name),'launch','rsp.launch.py'
                )]), launch_arguments={'use_sim_time': 'true'}.items()
    )

    world = os.path.join(get_package_share_directory(package_name), 'worlds', 'empty.world')

    # Gazebo launch file
    gazebo = IncludeLaunchDescription(
                PythonLaunchDescriptionSource([os.path.join(
                    get_package_share_directory('ros_gz_sim'), 'launch', 'gz_sim.launch.py')]),
                    launch_arguments={'gz_args': f'-r -v 4 {world}'}.items()
             )

    # Run the spawner node from the gazebo_ros package
    spawn_entity = TimerAction(period=10.0,
            actions=[Node(package='ros_gz_sim', executable='create',
                            arguments=['-topic', 'robot_description',
                                       '-name', 'crowd_robot','-z', '0.1'],
                            output='screen')])

    # 
    bridge = Node(
        package='ros_gz_bridge', executable='parameter_bridge',
        arguments=[
            '/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/odom@nav_msgs/msg/Odometry[gz.msgs.Odometry',
            '/tf@tf2_msgs/msg/TFMessage[gz.msgs.Pose_V',
            '/joint_states@sensor_msgs/msg/JointState[gz.msgs.Model',
            '/clock@rosgraph_msgs/msg/Clock[gz.msgs.Clock',
            '/scan@sensor_msgs/msg/LaserScan[gz.msgs.LaserScan',
            '/model/cone_1/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/model/cone_2/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/model/cone_3/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/model/cone_4/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/model/cone_5/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
            '/model/cone_6/cmd_vel@geometry_msgs/msg/Twist]gz.msgs.Twist',
        ],
        output='screen')


    # Launch them all!
    return LaunchDescription([
        rsp,
        gazebo,
        spawn_entity,
        bridge
    ])