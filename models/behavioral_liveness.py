"""
Behavioral Liveness Detection using MediaPipe
Detects: Blink, Head Turn (Left/Right)
"""

import cv2
import numpy as np
import mediapipe as mp
from typing import Dict, Optional, Tuple
from enum import Enum

class ChallengeType(Enum):
    BLINK_TWICE = "blink_twice"
    TURN_HEAD_LEFT = "turn_head_left"
    TURN_HEAD_RIGHT = "turn_head_right"

class BehavioralLivenessDetector:
    """
    Detects behavioral challenges for liveness verification.
    Uses MediaPipe Face Mesh for facial landmark detection.
    """
    
    def __init__(self):
        self.mp_face_mesh = mp.solutions.face_mesh
        self.face_mesh = self.mp_face_mesh.FaceMesh(
            max_num_faces=1,
            refine_landmarks=True,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        
        # Eye landmarks (MediaPipe Face Mesh)
        self.LEFT_EYE_INDICES = [33, 7, 163, 144, 145, 153, 154, 155, 133, 173, 157, 158, 159, 160, 161, 246]
        self.RIGHT_EYE_INDICES = [362, 382, 381, 380, 374, 373, 390, 249, 263, 466, 388, 387, 386, 385, 384, 398]
        
        # Head pose landmarks
        self.FACE_OVAL_INDICES = [10, 151, 9, 175, 152, 148, 176, 149, 150, 136, 172, 58, 132, 93, 234, 127, 162, 21, 54, 103, 67, 109]
        
        # Blink detection thresholds
        self.EAR_THRESHOLD = 0.25  # Eye Aspect Ratio threshold
        self.EAR_CONSECUTIVE_FRAMES = 2
        
        # Head turn thresholds
        self.HEAD_YAW_THRESHOLD = 20.0  # degrees
        
        # State tracking
        self.blink_count = 0
        self.consecutive_frames_below_threshold = 0
        self.last_ear = 0.0
        
    def calculate_ear(self, landmarks, eye_indices) -> float:
        """
        Calculate Eye Aspect Ratio (EAR) for blink detection.
        EAR = (vertical_dist_1 + vertical_dist_2) / (2 * horizontal_dist)
        """
        # Get eye landmark coordinates
        eye_points = np.array([
            [landmarks[idx].x, landmarks[idx].y] 
            for idx in eye_indices
        ])
        
        # Calculate vertical distances
        vertical_1 = np.linalg.norm(eye_points[1] - eye_points[5])
        vertical_2 = np.linalg.norm(eye_points[2] - eye_points[4])
        
        # Calculate horizontal distance
        horizontal = np.linalg.norm(eye_points[0] - eye_points[3])
        
        # Calculate EAR
        if horizontal == 0:
            return 0.0
        ear = (vertical_1 + vertical_2) / (2.0 * horizontal)
        return ear
    
    def calculate_head_yaw(self, landmarks) -> float:
        """
        Calculate head yaw angle (left/right turn).
        Returns angle in degrees. Positive = right, Negative = left.
        """
        # Use nose tip and face edges for yaw estimation
        nose_tip = landmarks[4]  # Nose tip landmark
        left_face = landmarks[234]  # Left face edge
        right_face = landmarks[454]  # Right face edge
        
        # Calculate distances
        left_dist = abs(nose_tip.x - left_face.x)
        right_dist = abs(nose_tip.x - right_face.x)
        
        # Estimate yaw angle (simplified)
        if left_dist + right_dist == 0:
            return 0.0
        
        # Normalize and convert to angle estimate
        ratio = (right_dist - left_dist) / (left_dist + right_dist)
        yaw_angle = ratio * 45.0  # Approximate conversion
        
        return yaw_angle
    
    def detect_blink(self, frame: np.ndarray) -> Dict:
        """
        Detect blink in frame.
        Returns: {
            'blinked': bool,
            'blink_count': int,
            'ear': float
        }
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if not results.multi_face_landmarks:
            return {
                'blinked': False,
                'blink_count': self.blink_count,
                'ear': 0.0,
                'face_detected': False
            }
        
        landmarks = results.multi_face_landmarks[0].landmark
        
        # Calculate EAR for both eyes
        left_ear = self.calculate_ear(landmarks, self.LEFT_EYE_INDICES)
        right_ear = self.calculate_ear(landmarks, self.RIGHT_EYE_INDICES)
        avg_ear = (left_ear + right_ear) / 2.0
        
        blinked = False
        
        # Detect blink: EAR drops below threshold
        if avg_ear < self.EAR_THRESHOLD:
            self.consecutive_frames_below_threshold += 1
            if (self.consecutive_frames_below_threshold >= self.EAR_CONSECUTIVE_FRAMES and 
                self.last_ear >= self.EAR_THRESHOLD):
                # Blink detected
                self.blink_count += 1
                blinked = True
        else:
            self.consecutive_frames_below_threshold = 0
        
        self.last_ear = avg_ear
        
        return {
            'blinked': blinked,
            'blink_count': self.blink_count,
            'ear': avg_ear,
            'face_detected': True
        }
    
    def detect_head_turn(self, frame: np.ndarray) -> Dict:
        """
        Detect head turn (left/right).
        Returns: {
            'turned_left': bool,
            'turned_right': bool,
            'yaw_angle': float
        }
        """
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.face_mesh.process(rgb_frame)
        
        if not results.multi_face_landmarks:
            return {
                'turned_left': False,
                'turned_right': False,
                'yaw_angle': 0.0,
                'face_detected': False
            }
        
        landmarks = results.multi_face_landmarks[0].landmark
        yaw_angle = self.calculate_head_yaw(landmarks)
        
        turned_left = yaw_angle < -self.HEAD_YAW_THRESHOLD
        turned_right = yaw_angle > self.HEAD_YAW_THRESHOLD
        
        return {
            'turned_left': turned_left,
            'turned_right': turned_right,
            'yaw_angle': yaw_angle,
            'face_detected': True
        }
    
    def check_challenge(self, frame: np.ndarray, challenge_type: ChallengeType) -> Dict:
        """
        Check if challenge is completed.
        Returns: {
            'completed': bool,
            'progress': float (0.0 to 1.0),
            'details': dict
        }
        """
        if challenge_type == ChallengeType.BLINK_TWICE:
            result = self.detect_blink(frame)
            progress = min(self.blink_count / 2.0, 1.0)
            return {
                'completed': self.blink_count >= 2,
                'progress': progress,
                'details': result
            }
        
        elif challenge_type == ChallengeType.TURN_HEAD_LEFT:
            result = self.detect_head_turn(frame)
            progress = 1.0 if result['turned_left'] else 0.0
            return {
                'completed': result['turned_left'],
                'progress': progress,
                'details': result
            }
        
        elif challenge_type == ChallengeType.TURN_HEAD_RIGHT:
            result = self.detect_head_turn(frame)
            progress = 1.0 if result['turned_right'] else 0.0
            return {
                'completed': result['turned_right'],
                'progress': progress,
                'details': result
            }
        
        return {
            'completed': False,
            'progress': 0.0,
            'details': {}
        }
    
    def reset(self):
        """Reset detector state"""
        self.blink_count = 0
        self.consecutive_frames_below_threshold = 0
        self.last_ear = 0.0

