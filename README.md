# 🤟 Vachha: Real-Time Sign Language Translator

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.100+-009688?logo=fastapi&logoColor=white)
![MediaPipe](https://img.shields.io/badge/MediaPipe-0.10+-blue?logo=google&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/scikit--learn-1.3+-F7931E?logo=scikit-learn&logoColor=white)

**Vachha** is a real-time Sign Language to Text & Speech translator built using AI, OpenCV, and MediaPipe. This 4th-year project aims to bridge the communication gap for the deaf and mute community by translating live hand gestures into readable text and audible speech directly in the browser.

## ✨ Features
* **Real-Time Tracking:** Uses Google's MediaPipe to extract 3D hand landmarks at high frame rates.
* **Custom ML Model:** Powered by a trained Random Forest classifier that analyzes 17 specific hand/finger angles to predict the correct sign.
* **Live UI Feedback:** Draws the skeletal hand-tracking directly over the webcam feed so users know the AI sees them.
* **Text-to-Speech (TTS):** Automatically speaks the translated signs out loud using browser-native APIs.
* **Modern Interface:** Clean, responsive UI with a built-in Dark/Light mode toggle.

## 🛠️ Tech Stack
* **Frontend:** HTML5, CSS3 (Modern Variables/Transitions), Vanilla JavaScript
* **Backend:** FastAPI (Python), Uvicorn
* **Computer Vision:** OpenCV, MediaPipe
* **Machine Learning:** Scikit-Learn, Pandas, Numpy

## 📂 Folder Structure
To ensure the backend runs correctly, the project relies on this specific directory structure:

```text
vaccha_project/
├── index.html               # Main frontend UI
├── style.css                  # UI styling and dark mode
├── script.js                  # Webcam capture and API fetching
├── requirements.txt           # Python dependencies
└── ml_core/
    ├── main.py                # FastAPI server and endpoints
    ├── ml_logic.py            # MediaPipe feature extraction logic
    ├── train_model.ipynb      # Jupyter notebook for training the ML model
    └── models/                # REQUIRED: Pre-trained model files
        ├── hand_landmarker.task
        ├── random_forest.pkl
        └── label_map.pkl
