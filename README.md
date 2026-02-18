# Radiology AI Workstation (Local)

A local-first, privacy-focused Clinical Decision Support Tool for Lung CT Analysis.
This system detects pulmonary nodules using YOLOv8, classifies malignancy using ResNet50, and generates structured PDF radiology reports with Grad-CAM explainability.

**⚠️ DISCLAIMER: This software is a Clinical Decision Support Tool. It is NOT a final diagnosis system. All findings must be reviewed by a certified radiologist.**

---

## Features
- **Local Privacy**: Runs 100% offline. No cloud uploads.
- **AI Pipeline**: 
  - Nodule Detection (YOLOv8)
  - Malignancy Classification (ResNet50)
  - Explainability (Grad-CAM Heatmaps)
- **Clinical Workflow**: Patient history tracking, Tumor growth calculation.
- **Reporting**: Auto-generated structured PDF reports.
- **Dark Mode UI**: Optimized for dark radiology reading rooms.

---

## Installation

### Prerequisites
- Python 3.9+
- Node.js 16+
- (Optional) CUDA-enabled GPU

### 1. Setup Backend
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Setup Frontend
```bash
cd frontend
npm install
```

### 3. Model Setup
Place your trained PyTorch models in `backend/models/`:
- `backend/models/best.pt` (YOLOv8)
- `backend/models/resnet50.pt` (ResNet50)

*Note: If models are missing, the system runs in MOCK MODE for demonstration purposes.*

---

## Running the Application

### Start Backend Server
```bash
# In backend/ directory
source venv/bin/activate
uvicorn main:app --reload --port 8000
```

### Start Frontend Client
```bash
# In frontend/ directory
npm run dev
```
Open your browser at `http://localhost:5173`.

---

## Usage Guide
1. **Patient Entry**: Enter Patient Name and Age to start a session.
2. **Upload**: Select a DICOM (`.dcm`) or Image (`.png/.jpg`) file.
3. **Analysis**: The AI processes the image (windowing -> detection -> classification).
4. **Review**: Check malignancy probability, confidence score, and visual overlays.
5. **Growth Stats**: If the patient has prior scans, growth % is shown.
6. **Report**: Click "Download Full Radiology Report" to get a PDF.

---

## Project Structure
```
radiology-ai-local/
├── backend/
│   ├── main.py          # API Server
│   ├── pipeline.py      # ML Inference (YOLO + ResNet)
│   ├── database.py      # SQLite Patient History
│   ├── report.py        # PDF Generator
│   ├── models/          # Place .pt files here
│   └── outputs/         # Generated images/reports
├── frontend/
│   ├── src/
│       ├── components/  # React UI Components
│       ├── api.js       # Axios Config
│   └── tailwind.config.js
└── README.md
```
