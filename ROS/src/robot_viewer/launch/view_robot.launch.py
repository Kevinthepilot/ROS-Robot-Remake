import os

from ament_index_python.packages import get_package_share_directory

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.substitutions import FindPackageShare
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

import xacro


def generate_launch_description():
    # Get the launch directory
    
    bringup_dir = get_package_share_directory('robot_viewer')
    use_sim_time = LaunchConfiguration('use_sim_time')
    use_gazebo = LaunchConfiguration('use_gazebo')
    
    declare_use_sim_time = DeclareLaunchArgument(
        'use_sim_time',
        default_value='False',  # or 'False' if you want default real-time
        description='Use simulation (Gazebo) clock if true'
    )
    declare_use_gazebo = DeclareLaunchArgument(
        'use_gazebo',
        default_value='True',
        description='Whether to start gazebo'
    )

    xacro_file = os.path.join(bringup_dir,'description','car.xacro')
    robot_description_config = xacro.process_file(xacro_file)
    start_robot_state_publisher_cmd = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        output='screen',
            parameters=[{'robot_description': robot_description_config.toxml()},
                {'use_sim_time': use_sim_time}]
    )

    start_gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource([
            PathJoinSubstitution([
                FindPackageShare('gazebo_ros'),
                'launch',
                'gazebo.launch.py'
            ])
        ]),
        condition=IfCondition(use_gazebo),
    )

    spawn_entity = Node(package='gazebo_ros', executable='spawn_entity.py',
                    arguments=['-topic', 'robot_description',
                                '-entity', 'robot'],
                    output='screen')
    
        
  
    # Create the launch description and populate
    ld = LaunchDescription()

    ld.add_action(declare_use_sim_time) 
    ld.add_action(declare_use_gazebo)

    ld.add_action(start_robot_state_publisher_cmd)
    ld.add_action(start_gazebo)
    ld.add_action(spawn_entity)


    return ld   
    