from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn
import datetime
import os

from vision import inspect_image
from kinematics import calculate_angles_for_target
from report import generate_html_report

app = FastAPI(title="Smart Robotic Arm API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for the session
session_data = {
    "inspections": [],
    "stats": {"total": 0, "pass": 0, "defect": 0}
}

# Mount static frontend directory
frontend_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_dir):
    app.mount("/dashboard", StaticFiles(directory=frontend_dir, html=True), name="frontend")

@app.get("/")
def read_root():
    return {"message": "Welcome to Smart Robotic Arm API! Visit /dashboard to view the UI."}

@app.post("/api/inspect")
async def perform_inspection(file: UploadFile = None):
    """
    Endpoint to trigger an inspection. If a file is provided, it processes it.
    Otherwise, it simulates an inspection on the conveyor.
    """
    image_bytes = None
    if file:
        image_bytes = await file.read()
        
    # 1. Vision Analysis
    vision_result = inspect_image(image_bytes)
    
    # 2. Inverse Kinematics (only if defect found or testing)
    ik_result = None
    if vision_result["status"] == "DEFECT" and vision_result["target_coord"]:
        ik_result = calculate_angles_for_target(vision_result["target_coord"])
        
    # 3. Save to Session
    session_data["stats"]["total"] += 1
    if vision_result["status"] == "PASS":
        session_data["stats"]["pass"] += 1
    else:
        session_data["stats"]["defect"] += 1
        
    inspection_record = {
        "id": session_data["stats"]["total"],
        "time": datetime.datetime.now().strftime("%H:%M:%S"),
        "status": vision_result["status"],
        "defect_reason": vision_result["defect_reason"],
        "target_coord": vision_result["target_coord"],
        "ik_result": ik_result,
        "image_b64": vision_result["image_b64"]
    }
    
    session_data["inspections"].append(inspection_record)
    
    return JSONResponse(content=inspection_record)

@app.get("/api/stats")
def get_stats():
    return JSONResponse(content=session_data["stats"])

@app.get("/api/report/download")
def download_report():
    """Generates and returns the PDF/HTML report."""
    report_path = os.path.join(os.path.dirname(__file__), "session_report.html")
    generate_html_report(session_data["inspections"], session_data["stats"], report_path)
    return FileResponse(report_path, media_type="text/html", filename=f"Inspection_Report_{datetime.datetime.now().strftime('%Y%m%d')}.html")

@app.post("/api/reset")
def reset_session():
    session_data["inspections"] = []
    session_data["stats"] = {"total": 0, "pass": 0, "defect": 0}
    return JSONResponse(content={"message": "Session reset successful."})

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
