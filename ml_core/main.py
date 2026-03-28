from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import pickle
import os
from ml_logic import get_detector, extract_features

app = FastAPI(title="Vachha Sign Language API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global variables
detector = None
rf_model = None
label_map = None

@app.on_event("startup")
async def load_models():
    global detector, rf_model, label_map
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    MODELS_DIR = os.path.join(BASE_DIR, "models")
    
    detector_path = os.path.join(MODELS_DIR, "hand_landmarker.task")
    detector = get_detector(detector_path)
    
    with open(os.path.join(MODELS_DIR, "random_forest.pkl"), "rb") as f:
        rf_model = pickle.load(f)
        
    with open(os.path.join(MODELS_DIR, "label_map.pkl"), "rb") as f:
        label_map = pickle.load(f)

@app.post("/translate")
async def translate_sign(file: UploadFile = File(...)):
    image_bytes = await file.read()
    
    # 1. Unpack both sets of data from our new logic
    features, ui_landmarks = extract_features(image_bytes, detector)
    
    if features is None:
        return {
            "status": "warning", 
            "translation": "",
            "landmarks": [] # Send empty array so frontend clears the old skeleton
        }
        
    # 2. Predict the letter
    numeric_prediction = rf_model.predict([features])[0]
    predicted_text = label_map.get(numeric_prediction, "?")
    
    # 3. Return the ultimate payload to your frontend
    return {
        "status": "success",
        "translation": predicted_text,
        "landmarks": ui_landmarks # The frontend canvas needs this!
    }