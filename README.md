# 🦾 Smart Robotic Arm for Quality Inspection

![Status](https://img.shields.io/badge/Status-Complete-success.svg)
![Python](https://img.shields.io/badge/Python-3.9+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-green.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.x-red.svg)

A professional simulation of an AI-driven robotic arm that inspects items on a conveyor belt. It utilizes computer vision for defect detection and calculates Inverse Kinematics (IK) for a 6-DOF manipulator to reject defective pieces.

## 🌟 Features

*   **Computer Vision (OpenCV)**: Analyzes items on a conveyor belt, detecting shape deformations or missing pieces using contour and moment analysis.
*   **Inverse Kinematics (IK)**: Custom algorithmic solver predicting exact Joint Angles (q1-q6) to reach the defective item's (X, Y, Z) coordinates.
*   **Modern Web Dashboard**: An ultra-responsive, beautiful control center built with TailwindCSS featuring dynamic IK visualizers, live camera feeds, and real-time statistics.
*   **Automated PDF/HTML Reports**: Generates detailed shift summaries and session logs automatically.
*   **RoboDK Integration**: A dedicated API script (`robodk_integration.py`) to connect the Python logic directly to an industrial robotics software for true simulation.

## 📁 Project Structure

```text
📦 smart-robotic-arm
 ┣ 📂 backend
   ┣ 📜 main.py          # FastAPI REST API
   ┣ 📜 vision.py        # OpenCV processing & defect logic
   ┣ 📜 kinematics.py    # Inverse Kinematics solver
   ┗ 📜 report.py        # HTML reporting module
 ┣ 📂 frontend
   ┣ 📜 index.html       # Dashboard UI
   ┗ 📜 app.js           # Frontend logic
 ┣ 📂 robodk_sim
   ┗ 📜 robodk_integration.py # RoboDK communication
 ┗ 📜 requirements.txt   # Dependencies
```

## 🚀 Quick Start Guide

### 1. Install Dependencies
Make sure you have Python installed. Run:
```bash
pip install -r requirements.txt
```

### 2. Start the Backend Server
Navigate to the `backend` folder and start the FastAPI server:
```bash
cd backend
python main.py
```
*The server will start on `http://localhost:8000`*.

### 3. Open the Dashboard
Open your web browser and navigate to:
**[http://localhost:8000/dashboard/index.html](http://localhost:8000/dashboard/index.html)**
Here, you can click **"Simulate Inspection Cycle"** to trigger the AI analysis. The system randomly generates synthetic items (passed or defective) to demonstrate the logic.

### 4. Download Report
Click the **Report** button in the top right of the dashboard to download an automated quality assurance summary of the current session.

## 🤖 RoboDK Simulation (Optional)
If you have RoboDK installed and want to visualize the robot moving in 3D:
1. Open RoboDK.
2. In a new terminal, run: `python robodk_sim/robodk_integration.py`
3. The script will automatically insert a UR10 robot into your station and move it based on calculated Inverse Kinematics.

---
**Developed for Internship Project 2026.**
