import os
import pydicom
import numpy as np
import cv2
import torch
import torch.nn as nn
from torchvision import models, transforms
from PIL import Image
import matplotlib.pyplot as plt
import io

# Device configuration
DEVICE = torch.device('cuda' if torch.cuda.is_available() else 'cpu')

# Paths to models
YOLO_PATH = "models/best.pt"
RESNET_PATH = "models/resnet50.pt"

class MLPipeline:
    def __init__(self):
        self.yolo_model = None
        self.resnet_model = None
        self.load_models()

    def load_models(self):
        """Loads YOLO and ResNet models if available, else sets to None (Mock Mode)"""
        # Load YOLO
        if os.path.exists(YOLO_PATH):
            try:
                from ultralytics import YOLO
                self.yolo_model = YOLO(YOLO_PATH)
                print(f"YOLOv8 loaded from {YOLO_PATH}")
            except Exception as e:
                print(f"Error loading YOLO: {e}")
        else:
            print(f"YOLO model not found at {YOLO_PATH}. Running in MOCK mode.")

        # Load ResNet
        if os.path.exists(RESNET_PATH):
            try:
                self.resnet_model = models.resnet50(pretrained=False)
                # Modify last layer for 4 classes
                num_ftrs = self.resnet_model.fc.in_features
                self.resnet_model.fc = nn.Linear(num_ftrs, 4) 
                
                # Load state dict handling DataParallel 'module.' prefix
                state_dict = torch.load(RESNET_PATH, map_location=DEVICE)
                
                # Remove 'module.' prefix if present
                new_state_dict = {}
                for k, v in state_dict.items():
                    if k.startswith('module.'):
                        new_state_dict[k[7:]] = v
                    else:
                        new_state_dict[k] = v
                        
                self.resnet_model.load_state_dict(new_state_dict)
                self.resnet_model.to(DEVICE)
                self.resnet_model.eval()
                print(f"ResNet50 (Multi-Class) loaded from {RESNET_PATH}")
            except Exception as e:
                print(f"Error loading ResNet: {e}")
                import traceback
                traceback.print_exc()
        else:
            print(f"ResNet model not found at {RESNET_PATH}. Running in MOCK mode.")

    def preprocess_dicom(self, dicom_path):
        """Reads DICOM, applies lung windowing, normalizes to 0-255"""
        ds = pydicom.dcmread(dicom_path)
        image = ds.pixel_array.astype(np.float32)

        # Intercept and Slope
        intercept = getattr(ds, 'RescaleIntercept', -1024)
        slope = getattr(ds, 'RescaleSlope', 1)
        image = image * slope + intercept

        # Lung Windowing (Level -600, Width 1500)
        # Range: -1350 to 150
        window_center = -600
        window_width = 1500
        img_min = window_center - window_width // 2
        img_max = window_center + window_width // 2

        image = np.clip(image, img_min, img_max)
        
        # Normalize to 0-255
        image = ((image - img_min) / (img_max - img_min)) * 255.0
        image = image.astype(np.uint8)

        # Convert to 3-channel RGB for models
        image_rgb = cv2.cvtColor(image, cv2.COLOR_GRAY2RGB)
        return image_rgb

    def detect_nodules(self, image):
        """Runs YOLOv8 detection"""
        if self.yolo_model:
            # Lower confidence threshold to capture more potential nodules
            results = self.yolo_model(image, conf=0.01) 
            # Process results... returning first detection for simplicity
            for result in results:
                boxes = result.boxes
                if len(boxes) > 0:
                    # Get the boxes with highest confidence
                    sorted_boxes = sorted(boxes, key=lambda x: x.conf[0].item(), reverse=True)
                    box = sorted_boxes[0]
                    
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    conf = box.conf[0].item()
                    print(f"Nodule Found: {x1},{y1},{x2},{y2} Conf: {conf}")
                    return [int(x1), int(y1), int(x2), int(y2)], conf
            
            print("No nodules detected by YOLO.")
            return None, 0.0
        else:
            # Mock Detection: Center crop
            h, w, _ = image.shape
            center_x, center_y = w // 2, h // 2
            size = 50
            return [center_x-size, center_y-size, center_x+size, center_y+size], 0.88

    def classify_nodule(self, crop_img):
        """Runs ResNet50 classification (Multi-Class)"""
        CLASSES = [
            "Adenocarcinoma",
            "Large Cell Carcinoma",
            "Small Cell Carcinoma",
            "Squamous Cell Carcinoma"
        ]
        
        if self.resnet_model:
            transform = transforms.Compose([
                transforms.ToPILImage(),
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ])
            input_tensor = transform(crop_img).unsqueeze(0).to(DEVICE)
            
            with torch.no_grad():
                outputs = self.resnet_model(input_tensor)
                probs = torch.nn.functional.softmax(outputs, dim=1)
                
                # Get predicted class
                conf, pred_idx = torch.max(probs, 1)
                predicted_class = CLASSES[pred_idx.item()]
                confidence = conf.item()
                
            return predicted_class, confidence
        else:
            # Mock Classification
            import random
            class_idx = random.randint(0, 3)
            return CLASSES[class_idx], random.uniform(0.6, 0.99)

    def generate_gradcam(self, image, box):
        """Generates Grad-CAM overlay (Mock implementation for stability)"""
        # Create a heatmap overlay on the box region
        x1, y1, x2, y2 = box
        overlay = image.copy()
        
        # Color the nodule region red/orange as a heatmap simulation
        roi = overlay[y1:y2, x1:x2]
        heatmap = np.zeros_like(roi, dtype=np.uint8)
        heatmap[:, :, 2] = 255 # Red channel
        
        # Blend
        alpha = 0.5
        cv2.addWeighted(heatmap, alpha, roi, 1 - alpha, 0, roi)
        overlay[y1:y2, x1:x2] = roi
        
        return overlay

    def analyze(self, dicom_path):
        """Main pipeline execution"""
        # 1. Preprocess
        try:
            image = self.preprocess_dicom(dicom_path)
        except Exception as e:
             print(f"DICOM read failed: {e}. Trying fallback...")
             # Fallback for non-dicom testing (e.g. jpg)
             image_bgr = cv2.imread(dicom_path)
             if image_bgr is None:
                 print("Failed to load image via OpenCV fallback.")
                 return result, None, None
             image = cv2.cvtColor(image_bgr, cv2.COLOR_BGR2RGB)

        # 2. Detection
        print("Running YOLO inference...")
        box, conf = self.detect_nodules(image)
        print(f"Detection Result: Box={box}, Conf={conf}")
        
        result = {
            "nodules_detected": False,
            "tumor_size": 0,
            "malignancy_prob": 0.0,
            "classification": "Benign",
            "confidence": 0.0,
            "box": []
        }

        if box:
            result["nodules_detected"] = True
            result["confidence"] = conf
            result["box"] = box
            
            # Calculate size (mock pixels area for now)
            width = box[2] - box[0]
            height = box[3] - box[1]
            result["tumor_size"] = width * height

            # 3. Classification
            crop = image[box[1]:box[3], box[0]:box[2]]
            if crop.size > 0:
                pred_class, pred_conf = self.classify_nodule(crop)
                result["malignancy_prob"] = pred_conf # Using confidence as prob
                result["classification"] = pred_class

            # 4. Explainability (Grad-CAM)
            gradcam_img = self.generate_gradcam(image, box)
            
            # Draw bounding box on original image for visualization
            s_img = image.copy()
            cv2.rectangle(s_img, (box[0], box[1]), (box[2], box[3]), (0, 255, 0), 2)
            
            return result, s_img, gradcam_img
            
        return result, image, image

# Singleton instance
pipeline = MLPipeline()
