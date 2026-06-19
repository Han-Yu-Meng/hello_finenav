from fins import Node, Group, Agent, DefaultSource

def simulated_sensor_group():
    return Group([
        Node(
            package="ros_bridge",
            name="OdometrySubscriber",
            outputs={
                "msg": "/odom",
            },
            parameters={
                "topic": "/odom",
                "history": "Keep Last",
                "depth": "10",
                "reliability": "Reliable",
                "durability": "Volatile",
            },
        ),
        Node(
            package="ros_bridge",
            name="PointCloudSubscriber",
            outputs={
                "msg": "/cloud_registered_body",
            },
            parameters={
                "topic": "/cloud_for_lio",
                "history": "Keep Last",
                "depth": "10",
                "reliability": "Reliable",
                "durability": "Volatile",
            },
        ),
    ])
    
def path_planning_group():
    return Group([
        Node(
            package="ros_bridge",
            name="PoseStampedSubscriber",
            outputs={
                "msg": "/goal_pose",
            },
            parameters={
                "topic": "/goal_pose",
                "history": "Keep Last",
                "depth": "10",
                "reliability": "Reliable",
                "durability": "Volatile",
            },
        ),
        Node(
            package="finenav_simple_planner",
            name="SimplePlannerNode",
            inputs={
                "goal": "/goal_pose",
                "odom": "/odom",
            },
            outputs={
                "path": "/simple_path",
            },
        ),
        Node(
            package="ros_bridge",
            name="PathPublisher",
            inputs={
                "msg": "/simple_path",
            },
            parameters={
                "topic": "/simple_path",
                "history": "Keep Last",
                "depth": "1",
                "reliability": "Reliable",
                "durability": "Volatile",
            },
        ),
    ])

def terrain_map_group():
    return Group([
        Node(
            package="finenav_terrain_map",
            name="SimpleMapNode",
            inputs={
                "point_cloud": "/cloud_registered_body",
                "odom": "/odom",
            },
            outputs={
                "map": "/local_map",
            },
            servers={
                "is_tracking_unknown": "/is_tracking_unknown",
                "consider_footprint": "/consider_footprint",
                "is_collision": "/is_collision",
                "get_radius": "/get_radius",
                "get_cost": "/get_cost",
                "cost_at_pose": "/cost_at_pose",
                "get_base_frame_id": "/get_base_frame_id",
            },
        ),
        Node(
            package="ros_bridge",
            name="OccupancyGridPublisher",
            inputs={
                "msg": "/local_map",
            },
            parameters={
                "topic": "/local_map",
                "history": "Keep Last",
                "depth": "1",
                "reliability": "Reliable",
                "durability": "Volatile",
            },
        ),
    ])
    
def mppi_group():
    return Group([
        Node(
            package="finenav_mppi_controller",
            name="MPPIControllerNode",
            inputs={
                "reference_path": "/simple_path",
                "odom": "/odom",
            },
            outputs={
                "cmd_vel": "/cmd_vel",
                "optimal_path": "/optimal_path",
            },
            clients={
                "is_tracking_unknown": "/is_tracking_unknown",
                "consider_footprint": "/consider_footprint",
                "is_collision": "/is_collision",
                "get_radius": "/get_radius",
                "get_cost": "/get_cost",
                "cost_at_pose": "/cost_at_pose",
                "get_base_frame_id": "/get_base_frame_id",
            },
        ),
        Node(
            package="ros_bridge",
            name="PathPublisher",
            inputs={
                "msg": "/optimal_path",
            },
            parameters={
                "topic": "/optimal_path",
                "history": "Keep Last",
                "depth": "10",
                "reliability": "Reliable",
                "durability": "Volatile",
            },
        ),
        Node(
            package="ros_bridge",
            name="TwistPublisher",
            inputs={
                "msg": "/cmd_vel",
            },
            parameters={
                "topic": "/cmd_vel",
                "history": "Keep Last",
                "depth": "10",
                "reliability": "Reliable",
                "durability": "Volatile",
            },
        )
    ])
        
if __name__ == "__main__":
    with Agent(name="finenav_simulation") as agent:
        agent.add_config("simulation_config/mppi.yaml")
        agent.add_config("simulation_config/simple_map.yaml")
        
        agent.enable_debugging(full_backtrace=True)
        agent.enable_perf()
        
        with DefaultSource("finenav"):
            agent.launch(
                simulated_sensor_group(),
                path_planning_group(),
                terrain_map_group(),
                mppi_group()
            )

        agent.spin()