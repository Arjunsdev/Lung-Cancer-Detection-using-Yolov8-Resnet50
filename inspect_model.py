import torch
import torch.nn as nn
from torchvision import models
import os

RESNET_PATH = "backend/models/resnet50.pt"

def inspect_model():
    if not os.path.exists(RESNET_PATH):
        print(f"Model not found at {RESNET_PATH}")
        return

    try:
        # Try loading as state dict first (most common)
        state_dict = torch.load(RESNET_PATH, map_location='cpu')
        
        # Check if it's a full model or state_dict
        if isinstance(state_dict, nn.Module):
             print(f"Loaded full model. Output features: {state_dict.fc.out_features}")
             return

        if 'module.fc.weight' in state_dict:
            out_features = state_dict['module.fc.weight'].shape[0]
            print(f"Detected output classes (from module.fc.weight): {out_features}")
        elif 'fc.weight' in state_dict:
            out_features = state_dict['fc.weight'].shape[0]
            print(f"Detected output classes (from fc.weight): {out_features}")
        else:
             print("Could not find fc layer. Printing all keys to debug:")
             print(list(state_dict.keys()))

    except Exception as e:
        print(f"Error inspecting model: {e}")

if __name__ == "__main__":
    inspect_model()
