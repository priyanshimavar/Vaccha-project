import mediapipe as mp
import numpy as np
import cv2

def get_detector(model_path: str):
    """Initializes the MediaPipe Hand Landmarker for TWO hands."""
    BaseOptions = mp.tasks.BaseOptions
    HandLandmarker = mp.tasks.vision.HandLandmarker
    HandLandmarkerOptions = mp.tasks.vision.HandLandmarkerOptions
    VisionRunningMode = mp.tasks.vision.RunningMode

    options = HandLandmarkerOptions(
        base_options=BaseOptions(model_asset_path=model_path),
        running_mode=VisionRunningMode.IMAGE,
        num_hands=2, # Tracks up to 2 hands for ISL/complex signs
        min_hand_detection_confidence=0.5
    )
    return HandLandmarker.create_from_options(options)

def calculate_angle(a, b, c):
    """
    Calculates the 3D angle between three points (a, b, c) with b as the vertex.
    Returns the angle in degrees.
    """
    ba = np.array([a.x - b.x, a.y - b.y, a.z - b.z])
    bc = np.array([c.x - b.x, c.y - b.y, c.z - b.z])
    
    norm_ba = np.linalg.norm(ba)
    norm_bc = np.linalg.norm(bc)
    
    if norm_ba == 0 or norm_bc == 0:
        return 0.0
        
    dot_product = np.dot(ba, bc)
    angle_rad = np.arccos(np.clip(dot_product / (norm_ba * norm_bc), -1.0, 1.0))
    return np.degrees(angle_rad)

def calculate_ground_angle(wrist, middle_mcp):
    """
    Calculates the angle of the hand relative to the ground.
    Compares the vector of the hand to a straight-down Y-axis vector.
    """
    # Vector pointing from wrist to the base of the middle finger
    hand_vec = np.array([middle_mcp.x - wrist.x, middle_mcp.y - wrist.y, middle_mcp.z - wrist.z])
    # Vector pointing straight down (+1 on the Y-axis in image coordinates)
    down_vec = np.array([0, 1, 0])
    
    norm_hand = np.linalg.norm(hand_vec)
    if norm_hand == 0:
        return 0.0
        
    dot_product = np.dot(hand_vec, down_vec)
    angle_rad = np.arccos(np.clip(dot_product / norm_hand, -1.0, 1.0))
    return np.degrees(angle_rad)

def extract_features(image_bytes, detector):
    """
    Extracts 17 angles for the AI model and raw coordinates for the UI skeleton.
    """
    nparr = np.frombuffer(image_bytes, np.uint8)
    img_cv = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    
    if img_cv is None:
        return None, None

    img_rgb = cv2.cvtColor(img_cv, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=img_rgb)
    
    detection_result = detector.detect(mp_image)
    
    if not detection_result.hand_landmarks:
        return None, None
        
    # --- PART 1: UI DATA (For drawing the skeleton on your frontend) ---
    ui_landmarks = []
    # Loop through all detected hands and grab their coordinates for the UI
    for hand in detection_result.hand_landmarks:
        ui_landmarks.extend([{"x": lm.x, "y": lm.y, "z": lm.z} for lm in hand])
    
    # --- PART 2: AI DATA (Angle Calculation matching your CSV) ---
    # Default to 0s if a hand is not visible in the frame
    hand_features = {
        "Left": [0.0] * 8, 
        "Right": [0.0] * 8
    }
    
    # Feature 1: The 'both_hands' flag
    both_hands_flag = 1 if len(detection_result.hand_landmarks) == 2 else 0

    # Iterate through detected hands to calculate angles
    for idx, hand_landmarks in enumerate(detection_result.hand_landmarks):
        # MediaPipe identifies if it is the Left or Right hand
        handedness = detection_result.handedness[idx][0].category_name
        
        # 1. Finger bend angles (using the PIP joint as the vertex)
        thumb = calculate_angle(hand_landmarks[2], hand_landmarks[3], hand_landmarks[4])
        index = calculate_angle(hand_landmarks[5], hand_landmarks[6], hand_landmarks[7])
        middle = calculate_angle(hand_landmarks[9], hand_landmarks[10], hand_landmarks[11])
        ring = calculate_angle(hand_landmarks[13], hand_landmarks[14], hand_landmarks[15])
        pinky = calculate_angle(hand_landmarks[17], hand_landmarks[18], hand_landmarks[19])
        
        # 2. Palm angles (approximating the CSV's left/right palm angles)
        palm_left = calculate_angle(hand_landmarks[0], hand_landmarks[5], hand_landmarks[17])
        palm_right = calculate_angle(hand_landmarks[5], hand_landmarks[0], hand_landmarks[17])
        
        # 3. Ground angle
        ground = calculate_ground_angle(hand_landmarks[0], hand_landmarks[9])
        
        # Save these 8 features to the correct hand dictionary
        hand_features[handedness] = [thumb, index, middle, ring, pinky, palm_left, palm_right, ground]

    # Combine everything into the exact 17-feature array the Kaggle dataset uses
    final_ai_features = [both_hands_flag] + hand_features["Left"] + hand_features["Right"]
    
    return final_ai_features, ui_landmarksssss