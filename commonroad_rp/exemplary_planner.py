import os
import sys
import copy
import numpy as np
from math import sin, cos
import importlib.resources as pkg_resources
# CommonRoad
from commonroad.planning.planning_problem import PlanningProblem
from commonroad.scenario.scenario import Scenario
from commonroad.scenario.state import InitialState, CustomState
from commonroad_route_planner.route_planner import RoutePlanner
# reactive planner
import commonroad_rp
from commonroad_rp.reactive_planner import ReactivePlanner
from commonroad_rp.utility.config import ReactivePlannerConfiguration
from commonroad_rp.utility.utils_coordinate_system import CoordinateSystem


def simulate_with_exemplary_planner(current_scenario: Scenario,
                                    state_current_ego: [InitialState, CustomState], planning_problem: PlanningProblem):
    # === 1. Load and update configuration ===
    resource_path = pkg_resources.files(commonroad_rp)
    path_config = os.path.join(resource_path, 'configurations/default.yaml')
    config = ReactivePlannerConfiguration.load(path_config)
    config.update(current_scenario, planning_problem=planning_problem)
    
    # === 2. Plan the route using the RoutePlanner ===
    # Starting from the initial route, we keep following successor lanelets to form a continuous reference trajectory for the planner.
    route_planner = RoutePlanner(config.scenario.lanelet_network, config.planning_problem)
    # Perform route planning and retrieve the first feasible route
    route = route_planner.plan_routes().retrieve_first_route()
    # Extract the reference path from the planned route
    reference_path = route.reference_path
    # Get the last lanelet in the planned route
    reference_lanelet = current_scenario.lanelet_network.find_lanelet_by_id(route.lanelet_ids[-1])
    # If the current lanelet has a successor, keep extending the reference path
    while reference_lanelet.successor:
        lanelet_id = reference_lanelet.successor[0]
        reference_lanelet = current_scenario.lanelet_network.find_lanelet_by_id(lanelet_id)
        reference_path = np.vstack((reference_path, reference_lanelet.center_vertices[1:]))
    
    # === 3. Initialize the Reactive Planner ===
    # ReactivePlanner is a motion planner that generates reactive trajectories for an autonomous vehicle, 
    # based on the current vehicle state and a predefined reference path.
    planner = ReactivePlanner(config)
    # Set the initial state of the ego vehicle
    planner.x_0 = state_current_ego
    # Ensure necessary state attributes exist
    if not hasattr(planner.x_0, 'steering_angle'):
        planner.x_0.steering_angle = 0
    if not hasattr(planner.x_0, 'yaw_rate'):
        planner.x_0.yaw_rate = 0

    # === 4. Set reference path and target velocity ===
    # Provide the reactive planner with the path it should follow
    planner.set_reference_path(reference_path)
    # Set the desired speed. If the desired velocity is not explicitly set by the user, the ReactivePlanner will automatically determine a suitable desired velocity 
    planner.set_desired_velocity(current_speed=planner.x_0.velocity)

    # === 5. Suppress error output during planning ===
    sys.stderr = open(os.devnull, 'w')

    try:
        # === 6. Reset planner and plan trajectory ===
        planner.reset(config, collision_checker=planner.collision_checker,
                      coordinate_system=CoordinateSystem(reference_path))
        # trajectory planning
        optimal = planner.plan()
        next_state = optimal[0].state_list[1]

    except:
        # === 7. If planning fails, apply emergency deceleration to full stop ===
        # gently decelerate and move forward a bit
        next_state = copy.deepcopy(state_current_ego)
        next_state.steering_angle = 0.0 # go straight
        a = -2.0 # deceleration [m/s²]
        dt = 0.1 # time step [s]
        # Only apply movement if vehicle is currently moving
        if next_state.velocity > 0:
            v = next_state.velocity
            x, y = next_state.position
            o = next_state.orientation
            # Move forward according to current velocity and heading
            next_state.position = np.array([x + v * cos(o) * dt, y + v * sin(o) * dt])
            # Reduce velocity based on acceleration and time step
            next_state.velocity += a * dt
    
    # === 8. Restore standard error output ===
    sys.stderr = sys.__stderr__

    return next_state