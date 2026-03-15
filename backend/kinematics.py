import numpy as np
import math

class Simple6DOFArmIK:
    """
    A simplified Inverse Kinematics solver for a generic 6-DOF robotic arm.
    Uses generic link lengths. 
    Returns joint angles (q1 to q6) in degrees.
    """
    def __init__(self):
        # Generic link lengths (cm or mm, keeping normalized units for simulation)
        self.L1 = 15.0  # Base to shoulder
        self.L2 = 20.0  # Upper arm
        self.L3 = 18.0  # Forearm
        self.L4 = 10.0  # Wrist offset
        
    def solve_ik(self, target_xyz):
        """
        Solves IK for target (x, y, z) trying to keep the end-effector pointing downwards
        (typical for pick and place operations on a conveyor).
        """
        x = target_xyz['x']
        y = target_xyz['y']
        z = target_xyz['z']
        
        # Mapping 2D camera coordinates (0 to 400px) to Robot Workspace (-20 to 20cm)
        # Assuming camera is mounted above looking at the center
        scaled_x = (x - 200) / 10.0  # Map 200px -> 0cm
        scaled_y = (y - 200) / 10.0
        
        # Assuming conveyor is at Z=0 and arm base is at origin (0, 0, 0)
        # Arm reaches down to pick
        
        # 1. Base Joint Angle (q1)
        q1 = math.atan2(scaled_y, scaled_x)
        
        # Distance from base in XY plane
        r = math.sqrt(scaled_x**2 + scaled_y**2)
        
        # 2. To reach (r, z) with down-pointing wrist, the wrist center must be at:
        # (r, z + L4)
        wrist_z = z + self.L4 + 5.0 # Little offset for clearance
        wrist_r = r
        
        # Solve planar 2-link IK for L2 and L3
        # D = (x^2 + y^2 - L1^2 - L2^2) / (2 * L1 * L2)
        r_prime = math.sqrt(wrist_r**2 + (wrist_z - self.L1)**2)
        
        # Check reachability
        if r_prime > (self.L2 + self.L3):
            return {"reachable": False, "angles": [0,0,0,0,0,0], "error": "Target out of reach"}
            
        D = (wrist_r**2 + (wrist_z - self.L1)**2 - self.L2**2 - self.L3**2) / (2 * self.L2 * self.L3)
        # Constrain D to [-1, 1] due to floating point inaccuracies
        D = max(-1.0, min(1.0, D))
        
        q3 = math.atan2(-math.sqrt(1 - D**2), D) # Elbow up/down config
        
        q2 = math.atan2(wrist_z - self.L1, wrist_r) - math.atan2(self.L3 * math.sin(q3), self.L2 + self.L3 * math.cos(q3))
        
        # For a top-down pick, we want the wrist to point straight down.
        # So q2 + q3 + q4 = -pi/2
        q4 = -math.pi/2 - (q2 + q3)
        
        # Wrist rotation q5 and q6 can be set to 0 to keep it steady
        q5 = 0.0
        q6 = 0.0
        
        angles_rad = [q1, q2, q3, q4, q5, q6]
        angles_deg = [math.degrees(a) for a in angles_rad]
        
        return {
            "reachable": True,
            "angles": [round(a, 2) for a in angles_deg],
            "xyz_scaled": [round(scaled_x, 2), round(scaled_y, 2), round(z, 2)]
        }

def calculate_angles_for_target(target_coord):
    if not target_coord:
        return {"reachable": False, "angles": [0,0,0,0,0,0]}
    solver = Simple6DOFArmIK()
    return solver.solve_ik(target_coord)

if __name__ == "__main__":
    res = calculate_angles_for_target({"x": 150, "y": 250, "z": 0})
    print(res)
