from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import shutil
import os
from datetime import datetime
from typing import Optional

# Import database module
from fastapi.responses import FileResponse
from database import init_db, get_or_create_patient, save_analysis_result, get_last_study, get_patient_history, get_study_by_id, get_patient
from report import generate_pdf_report

app = FastAPI(title="Radiology AI Workstation", description="Local Lung CT Analysis System")

# CORS Setup - Enable connections from React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For local dev, allow all. In prod, specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure directories exist
os.makedirs("outputs", exist_ok=True)
os.makedirs("outputs/images", exist_ok=True)
os.makedirs("models", exist_ok=True) # Place .pt files here

# Serve static files (images/reports)
app.mount("/outputs", StaticFiles(directory="outputs"), name="outputs")

# Initialize Database on startup
@app.on_event("startup")
def startup_event():
    init_db()

@app.get("/")
def read_root():
    return {"status": "Radiology AI System Online"}

class PatientData(BaseModel):
    name: str
    age: int

@app.get("/history/{patient_name}")
def history(patient_name: str):
    return get_patient_history(patient_name)

@app.post("/analyze")
async def analyze_scan(
    name: str = Form(...),
    age: int = Form(...),
    file: UploadFile = File(...)
):
    try:
        # 1. Save uploaded file temporarily
        file_location = f"outputs/images/temp_{file.filename}"
        with open(file_location, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # 2. Get/Create Patient
        patient_id = get_or_create_patient(name, age)
        
        # 3. Get Previous History for Growth Calc
        last_study = get_last_study(patient_id)
        
        # 4. Run ML Pipeline
        from pipeline import pipeline
        result, result_img, gradcam_img = pipeline.analyze(file_location)
        
        # Save processed images
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        base_name = os.path.basename(file_location)
        
        # Save detection image
        det_img_path = f"outputs/images/det_{timestamp}_{base_name}.png"
        import cv2
        cv2.imwrite(det_img_path, result_img) # Saved as BGR by opencv
        
        # Save GradCAM image
        grad_img_path = f"outputs/images/grad_{timestamp}_{base_name}.png"
        cv2.imwrite(grad_img_path, gradcam_img)

        # Update result dict with paths
        result['image_path'] = det_img_path
        result['gradcam_path'] = grad_img_path
        result['growth_percentage'] = 0.0
        
        # Calculate Growth
        if last_study and last_study['tumor_size_pixels'] and last_study['tumor_size_pixels'] > 0:
            if result['tumor_size'] > 0:
                prev_size = last_study['tumor_size_pixels']
                current_size = result['tumor_size']
                growth = ((current_size - prev_size) / prev_size) * 100
                result['growth_percentage'] = round(growth, 1)

        # 5. Save Result to DB
        study_id = save_analysis_result(patient_id, result)
        
        return {
            "status": "success",
            "patient_id": patient_id,
            "study_id": study_id,
            "analysis": result
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/report/{study_id}")
async def get_report(study_id: int):
    try:
        study = get_study_by_id(study_id)
        if not study:
            raise HTTPException(status_code=404, detail="Study not found")
            
        patient = get_patient(study['patient_id'])
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
            
        # Ensure output directory exists
        os.makedirs("outputs/reports", exist_ok=True)
        report_path = f"outputs/reports/report_{study_id}.pdf"
        
        generate_pdf_report(
            patient['name'],
            patient['age'],
            study,
            report_path
        )
        
        return FileResponse(report_path, media_type='application/pdf', filename=f"Report_{patient['name']}_{study['study_date']}.pdf")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
