import numpy as np
from commonroad.scenario.state import CustomState
from commonroad.scenario.trajectory import Trajectory
from commonroad.common.solution import Solution, PlanningProblemSolution, VehicleType, VehicleModel, CostFunction
from commonroad_route_planner.route_planner import RoutePlanner

def plan_motion(scenario, planning_problem):
    """
    BASELINE AI TEMPLATE: 'Pure Pursuit Integrator'
    This AI mathematically simulates the vehicle's steering and acceleration 
    to follow the center of the road. 
    
    WEAKNESS: It ignores other cars! Students must upgrade this to avoid collisions.
    """
    # 1. Get the path to follow
    route_planner = RoutePlanner(scenario, planning_problem)
    routes = route_planner.plan_routes()
    route = routes[0] if isinstance(routes, list) else routes.retrieve_first_route()
    ref_path = route.reference_path

    init_state = planning_problem.initial_state
    dt = scenario.dt
    L = 2.8496 # Wheelbase for BMW 320i

    # Safely extract ALL required initial state fields
    x, y = init_state.position
    yaw = init_state.orientation
    v = getattr(init_state, 'velocity', 5.0)
    accel = getattr(init_state, 'acceleration', 0.0)
    steer = getattr(init_state, 'steering_angle', 0.0)
    time_step = init_state.time_step

    states = []
    
    current_state = CustomState(
        position=np.array([x, y]), orientation=yaw, velocity=v,
        acceleration=accel, steering_angle=steer, time_step=time_step
    )
    states.append(current_state)

    # Calculate how many steps we have until the goal time expires
    max_time = 150 # Fallback
    goal_state = planning_problem.goal.state_list[0]
    if hasattr(goal_state, 'time_step'):
        if hasattr(goal_state.time_step, 'end'): max_time = goal_state.time_step.end
        elif hasattr(goal_state.time_step, 'exact'): max_time = goal_state.time_step.exact

    # --- NEW: Find the actual Goal Center, not just the end of the road ---
    if hasattr(goal_state, 'position') and hasattr(goal_state.position, 'center'):
        goal_center = goal_state.position.center
    else:
        goal_center = ref_path[-1] # Fallback if goal lacks a position

    # 2. Forward Simulation Loop
    for step in range(max_time - time_step):
        
        # --- A. PURE PURSUIT CONTROLLER ---
        lookahead_dist = max(5.0, 1.5 * v) # Look ahead based on speed
        
        distances = np.linalg.norm(ref_path - np.array([x, y]), axis=1)
        closest_idx = np.argmin(distances)
        target_idx = closest_idx
        
        for i in range(closest_idx, len(ref_path)):
            if np.linalg.norm(ref_path[i] - np.array([x, y])) > lookahead_dist:
                target_idx = i
                break
                
        tx, ty = ref_path[target_idx]
        
        alpha = np.arctan2(ty - y, tx - x) - yaw
        alpha = (alpha + np.pi) % (2 * np.pi) - np.pi 
        target_steer = np.arctan2(2 * L * np.sin(alpha), lookahead_dist)
        target_steer = np.clip(target_steer, -0.8, 0.8) 
        
        # --- NEW: Brake based on distance to the yellow box (Goal Center) ---
        dist_to_goal = np.linalg.norm(goal_center - np.array([x, y]))
        
        target_accel = 0.5 if v < 10.0 else 0.0
        if dist_to_goal < 15.0:  # Start braking 15 meters away from the goal
            target_accel = -3.0  # Hard brake

        # --- B. EULER INTEGRATION ---
        x_new = x + v * np.cos(yaw) * dt
        y_new = y + v * np.sin(yaw) * dt
        yaw_new = yaw + (v / L) * np.tan(target_steer) * dt
        v_new = max(v + target_accel * dt, 0.0) 
        
        time_step += 1
        
        new_state = CustomState(
            position=np.array([x_new, y_new]), orientation=yaw_new, velocity=v_new,
            acceleration=target_accel, steering_angle=target_steer, time_step=time_step
        )
        states.append(new_state)
        
        x, y, yaw, v = x_new, y_new, yaw_new, v_new
        
        # --- NEW: Stop early if physically parked near the Goal Center ---
        if dist_to_goal < 3.0 and v < 0.5:
            break

    # 3. Create Solution
    trajectory = Trajectory(initial_time_step=init_state.time_step, state_list=states)
    pp_solution = PlanningProblemSolution(
        planning_problem_id=planning_problem.planning_problem_id,
        vehicle_type=VehicleType.BMW_320i, vehicle_model=VehicleModel.KS,
        cost_function=CostFunction.JB1, trajectory=trajectory
    )
    
    return Solution(scenario.scenario_id, [pp_solution])