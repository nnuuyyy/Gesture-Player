import cv2
import numpy as np
import os
import math
import urllib.request
import mediapipe as mp
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

class HandDetector:
    """
    Hand Tracking & Gesture Recognition using MediaPipe Tasks API (Python 3.13 Compatible).
    Detects hands, classifies Left vs Right, counts extended fingers, and detects pinch gestures.
    """
    MODEL_URL = "https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task"
    
    # 21 Hand Connections for custom skeletal drawing
    HAND_CONNECTIONS = [
        (0, 1), (1, 2), (2, 3), (3, 4),        # Thumb
        (0, 5), (5, 6), (6, 7), (7, 8),        # Index
        (5, 9), (9, 10), (10, 11), (11, 12),   # Middle
        (9, 13), (13, 14), (14, 15), (15, 16), # Ring
        (13, 17), (0, 17), (17, 18), (18, 19), (19, 20) # Pinky
    ]

    def __init__(self, model_path="E:/GestureChordPlayer/hand_landmarker.task", max_hands=2, detection_con=0.5, track_con=0.5, **kwargs):
        self.model_path = model_path
        self.max_hands = max_hands
        self.detection_con = detection_con
        self.track_con = track_con

        # Download model task file if not present
        if not os.path.exists(self.model_path):
            print(f"Mengunduh model hand_landmarker.task ke {self.model_path}...")
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            urllib.request.urlretrieve(self.MODEL_URL, self.model_path)
            print("Pengunduhan model selesai.")

        # Initialize MediaPipe HandLandmarker Task
        base_options = python.BaseOptions(model_asset_path=self.model_path)
        options = vision.HandLandmarkerOptions(
            base_options=base_options,
            num_hands=self.max_hands,
            min_hand_detection_confidence=self.detection_con,
            min_hand_presence_confidence=self.detection_con,
            min_tracking_confidence=self.track_con
        )
        self.detector = vision.HandLandmarker.create_from_options(options)

    def find_hands(self, img, draw=True):
        """
        Processes image and returns hands list with landmark information,
        handedness classification, finger count, and gesture state.
        """
        h, w, _ = img.shape
        rgb_img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_img)

        # Run hand landmark detection
        results = self.detector.detect(mp_image)

        hands_info = []

        if results.hand_landmarks and results.handedness:
            for hand_landmarks, handedness_cat in zip(results.hand_landmarks, results.handedness):
                # Category label: "Left" or "Right"
                label = handedness_cat[0].category_name
                score = handedness_cat[0].score

                # Extract pixel coordinates [(cx, cy), ...]
                lm_list = []
                for lm in hand_landmarks:
                    cx, cy = int(lm.x * w), int(lm.y * h)
                    lm_list.append((cx, cy))

                # Draw custom hand skeleton overlay if enabled
                if draw:
                    self._draw_skeleton(img, lm_list, label)

                # Determine extended fingers & gestures
                fingers_open = self._get_extended_fingers(lm_list)
                finger_count = sum(fingers_open)
                is_pinch = self._check_pinch(lm_list)

                hands_info.append({
                    'label': label,           # "Left" or "Right"
                    'lm_list': lm_list,       # 21 landmarks
                    'fingers': fingers_open,   # [thumb, index, middle, ring, pinky]
                    'count': finger_count,    # integer 0..5
                    'is_pinch': is_pinch,
                    'score': score
                })

        return img, hands_info

    def _draw_skeleton(self, img, lm_list, label):
        """Draws glowing skeletal joints and connections on screen."""
        line_color = (0, 255, 128) if label == "Left" else (255, 200, 0)
        joint_color = (255, 255, 255)

        # Draw bones
        for start_idx, end_idx in self.HAND_CONNECTIONS:
            pt1 = lm_list[start_idx]
            pt2 = lm_list[end_idx]
            cv2.line(img, pt1, pt2, line_color, 2, cv2.LINE_AA)

        # Draw joints
        for idx, (cx, cy) in enumerate(lm_list):
            radius = 5 if idx in [4, 8, 12, 16, 20] else 3
            cv2.circle(img, (cx, cy), radius, joint_color, -1, cv2.LINE_AA)
            cv2.circle(img, (cx, cy), radius + 1, line_color, 1, cv2.LINE_AA)

    def _get_extended_fingers(self, lm_list):
        """
        Determines extended status for 5 fingers [Thumb, Index, Middle, Ring, Pinky].
        Uses orientation-independent distance metrics relative to wrist (landmark 0).
        """
        fingers = []
        wrist = lm_list[0]

        # 1. Thumb (Tip: 4, IP: 3, Pinky MCP: 17)
        thumb_tip = lm_list[4]
        thumb_ip = lm_list[3]
        pinky_mcp = lm_list[17]

        dist_tip_pinky = math.hypot(thumb_tip[0] - pinky_mcp[0], thumb_tip[1] - pinky_mcp[1])
        dist_ip_pinky = math.hypot(thumb_ip[0] - pinky_mcp[0], thumb_ip[1] - pinky_mcp[1])
        
        thumb_open = dist_tip_pinky > (dist_ip_pinky * 1.1)
        fingers.append(1 if thumb_open else 0)

        # 2. Four Fingers (Index: 8, Middle: 12, Ring: 16, Pinky: 20)
        for tip_id in [8, 12, 16, 20]:
            pip_id = tip_id - 2
            tip_pos = lm_list[tip_id]
            pip_pos = lm_list[pip_id]

            dist_tip_wrist = math.hypot(tip_pos[0] - wrist[0], tip_pos[1] - wrist[1])
            dist_pip_wrist = math.hypot(pip_pos[0] - wrist[0], pip_pos[1] - wrist[1])

            fingers.append(1 if dist_tip_wrist > dist_pip_wrist * 1.15 else 0)

        return fingers

    def _check_pinch(self, lm_list):
        """Checks if Thumb tip (4) and Index tip (8) are pinched together."""
        thumb_tip = lm_list[4]
        index_tip = lm_list[8]
        dist = math.hypot(thumb_tip[0] - index_tip[0], thumb_tip[1] - index_tip[1])
        return dist < 35
