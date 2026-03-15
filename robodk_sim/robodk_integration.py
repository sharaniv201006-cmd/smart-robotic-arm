"""
Stand-alone RoboDK Integration Script for Smart Robotic Arm
This script demonstrates how to connect to RoboDK, add a generic UR10 robot, 
and command it using Inverse Kinematics calculated from the backend.
Requires a running instance of RoboDK (can be the free version).
"""

from robodk.robolink import *  # RoboDK API
from robodk.robomath import *  # Robot tools
import sys
import time

def setup_robodk_station():
    # Start RoboDK API
    RDK = Robolink()
    
    # Check if a station is open, if not create a new empty one
    station = RDK.ActiveStation()
    if not station.Valid():
        RDK.AddFile("Station_Smart_Inspection")
        station = RDK.ActiveStation()
        
    print("Connected to RoboDK!")
    
    # Load a UR10 robot from RoboDK online library if not present
    robot = RDK.Item('UR10', ITEM_TYPE_ROBOT)
    if not robot.Valid():
        print("Robot not found. Attempting to add UR10 from library...")
        # Path to UR10 in default RoboDK library
        robot_file = RDK.getParam('PATH_LIBRARY') + '/UR10.robot'
        robot = RDK.AddFile(robot_file)
        
    if not robot.Valid():
        print("Failed to load robot. Make sure RoboDK is installed properly.")
        sys.exit()
        
    print("Ready to receive coordinates for inspection.")
    return RDK, robot

def move_robot_to_target(robot, joint_angles):
    """
    Moves the robot to the specific joint angles calculated by the IK solver.
    joint_angles should be a list of 6 values in degrees.
    """
    print(f"Moving to Target Joints: {joint_angles}")
    try:
        # MoveJ requires joint values
        robot.setSpeed(50)  # Safe speed
        robot.MoveJ(joint_angles)
        print("Target Reached. Simulating pick operation...")
        time.sleep(1)
        # Move back to start
        robot.MoveJ([0, -90, -90, -90, 90, 0]) 
    except Exception as e:
        print(f"Movement failed: {e}")

if __name__ == "__main__":
    print("==========================================")
    print("   RoboDK Integration - Smart Arm         ")
    print("==========================================")
    
    try:
        rdk, rob = setup_robodk_station()
        
        # Move to home position
        home_joints = [0, -90, -90, -90, 90, 0]
        rob.MoveJ(home_joints)
        
        # Example Simulated Target (Calculated from vision/kinematics.py)
        # Base rotation 45 deg, elbow up.
        mock_defect_target = [45.0, -85.0, -100.0, -85.0, 90.0, 0.0]
        
        print("\nWaiting for simulated trigger from vision system...")
        time.sleep(2)
        
        print("\n--- DEFECT DETECTED! ---")
        move_robot_to_target(rob, mock_defect_target)
        
        print("\nItem Rejected. Returning to ready state.")
        
    except Exception as e:
        print(f"RoboDK Connection Error: {e}")
        print("Make sure RoboDK is installed and running on your machine.")
