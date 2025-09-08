# config.py - Configuration settings for the application
"""
Configuration file for AI Fitness Trainer
Contains all adjustable parameters for pose estimation and exercise analysis
"""

class Config:
    """Main configuration class"""
    
    # Application Settings
    APP_NAME = "AI Fitness Trainer"
    APP_VERSION = "1.0.0"
    APP_AUTHOR = "Pose Estimation Solutions"
    
    # Video Settings
    VIDEO_WIDTH = 640
    VIDEO_HEIGHT = 480
    VIDEO_FPS = 30
    CAMERA_INDEX = 0
    MIRROR_VIDEO = False
    
    # MediaPipe Settings
    POSE_DETECTION_CONFIDENCE = 0.5
    POSE_TRACKING_CONFIDENCE = 0.5
    POSE_MODEL_COMPLEXITY = 1  # 0, 1, or 2 (higher = more accurate but slower)
    
    # Exercise Analysis Thresholds
    SQUAT_THRESHOLDS = {
        'good_depth_angle': 90,      # Knee angle for good squat depth
        'full_extension_angle': 160,  # Knee angle for full extension
        'knee_safety_margin': 10,     # Degrees of safety margin
        'hip_alignment_tolerance': 30  # Hip alignment tolerance
    }
    
    PUSHUP_THRESHOLDS = {
        'good_depth_angle': 90,       # Elbow angle for good depth
        'full_extension_angle': 160,   # Elbow angle for full extension
        'body_alignment_tolerance': 50, # Body straightness tolerance
        'shoulder_alignment_tolerance': 20
    }
    
    LUNGE_THRESHOLDS = {
        'good_depth_angle': 90,       # Knee angle for good lunge depth
        'full_extension_angle': 150,   # Knee angle for standing position
        'balance_tolerance': 25,       # Balance tolerance
        'step_distance_min': 0.3      # Minimum step distance ratio
    }
    
    PLANK_THRESHOLDS = {
        'good_alignment_min': 160,    # Minimum body alignment angle
        'good_alignment_max': 200,    # Maximum body alignment angle
        'stability_tolerance': 5,      # Stability tolerance in degrees
        'hold_time_minimum': 10       # Minimum hold time in seconds
    }
    
    # Feedback Settings
    FEEDBACK_COLORS = {
        'good': (0, 255, 0),      # Green
        'warning': (0, 255, 255), # Yellow
        'error': (0, 0, 255),     # Red
        'neutral': (255, 255, 255) # White
    }
    
    # Voice Feedback Settings
    VOICE_ENABLED = True
    VOICE_RATE = 150              # Words per minute
    VOICE_VOLUME = 0.9            # Volume level (0.0 - 1.0)
    VOICE_LANGUAGE = 'en'         # Language code
    
    # Database Settings
    DATABASE_PATH = "workout_history.db"
    BACKUP_DATABASE = True
    AUTO_SAVE_SESSIONS = True
    
    # GUI Settings
    WINDOW_WIDTH = 1200
    WINDOW_HEIGHT = 800
    UPDATE_INTERVAL = 33          # milliseconds (30 FPS)
    STATS_UPDATE_INTERVAL = 1000  # milliseconds (1 second)
    
    # Performance Settings
    ENABLE_GPU_ACCELERATION = False
    MAX_DETECTION_PERSONS = 1
    FRAME_SKIP_COUNT = 0          # Skip frames for performance (0 = no skip)
    
    # Calibration Settings
    CALIBRATION_SAMPLES = 30      # Samples for user calibration
    ENABLE_AUTO_CALIBRATION = True
    CALIBRATION_SENSITIVITY = 0.1

# utils.py - Utility functions
"""
Utility functions for the AI Fitness Trainer application
"""

import json
import os
import logging
from datetime import datetime
import numpy as np
import cv2

class Logger:
    """Custom logging setup"""
    
    @staticmethod
    def setup_logging(log_level=logging.INFO, log_file=None):
        """Setup application logging"""
        if log_file is None:
            log_file = f"ai_fitness_trainer_{datetime.now().strftime('%Y%m%d')}.log"
        
        logging.basicConfig(
            level=log_level,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        return logging.getLogger(__name__)

class MathUtils:
    """Mathematical utility functions"""
    
    @staticmethod
    def calculate_distance(point1, point2):
        """Calculate Euclidean distance between two points"""
        return np.sqrt((point1[0] - point2[0])**2 + (point1[1] - point2[1])**2)
    
    @staticmethod
    def calculate_angle_3d(a, b, c):
        """Calculate angle between three 3D points"""
        a = np.array(a)
        b = np.array(b)
        c = np.array(c)
        
        ba = a - b
        bc = c - b
        
        cosine_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc))
        cosine_angle = np.clip(cosine_angle, -1.0, 1.0)
        angle = np.arccos(cosine_angle)
        
        return np.degrees(angle)
    
    @staticmethod
    def smooth_angle(angles, window_size=5):
        """Apply moving average smoothing to angle measurements"""
        if len(angles) < window_size:
            return angles[-1] if angles else 0
        
        return np.mean(angles[-window_size:])
    
    @staticmethod
    def normalize_coordinates(landmarks, image_width, image_height):
        """Normalize landmark coordinates to image dimensions"""
        normalized = []
        for landmark in landmarks:
            normalized.append([
                landmark.x * image_width,
                landmark.y * image_height,
                landmark.z if hasattr(landmark, 'z') else 0
            ])
        return normalized

class FileUtils:
    """File and directory utility functions"""
    
    @staticmethod
    def ensure_directory_exists(directory):
        """Create directory if it doesn't exist"""
        if not os.path.exists(directory):
            os.makedirs(directory)
    
    @staticmethod
    def save_json(data, filepath):
        """Save data to JSON file"""
        try:
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=2)
            return True
        except Exception as e:
            logging.error(f"Error saving JSON file {filepath}: {e}")
            return False
    
    @staticmethod
    def load_json(filepath, default=None):
        """Load data from JSON file"""
        try:
            with open(filepath, 'r') as f:
                return json.load(f)
        except Exception as e:
            logging.error(f"Error loading JSON file {filepath}: {e}")
            return default if default is not None else {}
    
    @staticmethod
    def backup_file(filepath, backup_dir="backups"):
        """Create backup of a file"""
        if os.path.exists(filepath):
            FileUtils.ensure_directory_exists(backup_dir)
            filename = os.path.basename(filepath)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = os.path.join(backup_dir, f"{timestamp}_{filename}")
            
            try:
                import shutil
                shutil.copy2(filepath, backup_path)
                return backup_path
            except Exception as e:
                logging.error(f"Error creating backup: {e}")
                return None

class VideoUtils:
    """Video processing utility functions"""
    
    @staticmethod
    def get_available_cameras():
        """Get list of available camera indices"""
        available_cameras = []
        for i in range(10):  # Check first 10 indices
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available_cameras.append(i)
                cap.release()
        return available_cameras
    
    @staticmethod
    def get_camera_resolution(camera_index):
        """Get the resolution of a camera"""
        cap = cv2.VideoCapture(camera_index)
        if cap.isOpened():
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            cap.release()
            return width, height
        return None, None
    
    @staticmethod
    def optimize_camera_settings(cap, width=640, height=480, fps=30):
        """Optimize camera settings for best performance"""
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, width)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, height)
        cap.set(cv2.CAP_PROP_FPS, fps)
        cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)  # Reduce buffer size
        return cap

class CalibrationUtils:
    """User calibration utility functions"""
    
    @staticmethod
    def calculate_user_proportions(landmarks_list):
        """Calculate user body proportions for personalized thresholds"""
        if not landmarks_list:
            return None
        
        # Calculate average proportions
        proportions = {
            'torso_length': [],
            'arm_length': [],
            'leg_length': [],
            'shoulder_width': []
        }
        
        for landmarks in landmarks_list:
            # Extract key measurements
            # Implementation would depend on specific landmark indices
            pass
        
        # Return averaged proportions
        return {key: np.mean(values) for key, values in proportions.items() if values}
    
    @staticmethod
    def adapt_thresholds(base_thresholds, user_proportions):
        """Adapt exercise thresholds based on user proportions"""
        adapted_thresholds = base_thresholds.copy()
        
        # Adaptation logic based on user measurements
        # This would be implemented based on biomechanical research
        
        return adapted_thresholds

class PerformanceMonitor:
    """Monitor application performance"""
    
    def __init__(self):
        self.fps_counter = 0
        self.fps_start_time = datetime.now()
        self.frame_times = []
    
    def update_fps(self):
        """Update FPS counter"""
        self.fps_counter += 1
        current_time = datetime.now()
        elapsed = (current_time - self.fps_start_time).total_seconds()
        
        if elapsed >= 1.0:  # Update every second
            fps = self.fps_counter / elapsed
            self.fps_counter = 0
            self.fps_start_time = current_time
            return fps
        return None
    
    def record_frame_time(self, start_time):
        """Record frame processing time"""
        frame_time = (datetime.now() - start_time).total_seconds() * 1000  # milliseconds
        self.frame_times.append(frame_time)
        
        # Keep only last 100 frame times
        if len(self.frame_times) > 100:
            self.frame_times.pop(0)
        
        return frame_time
    
    def get_average_frame_time(self):
        """Get average frame processing time"""
        return np.mean(self.frame_times) if self.frame_times else 0

class ExerciseValidator:
    """Validate exercise detection and form analysis"""
    
    @staticmethod
    def validate_pose_landmarks(landmarks):
        """Validate that required landmarks are detected"""
        if not landmarks or not landmarks.landmark:
            return False
        
        # Check if key landmarks are visible (confidence > 0.5)
        required_landmarks = [
            11, 12, 13, 14, 15, 16,  # Upper body
            23, 24, 25, 26, 27, 28   # Lower body
        ]
        
        for landmark_idx in required_landmarks:
            if landmark_idx < len(landmarks.landmark):
                landmark = landmarks.landmark[landmark_idx]
                if landmark.visibility < 0.5:
                    return False
        
        return True
    
    @staticmethod
    def validate_exercise_position(exercise_type, landmarks, image_shape):
        """Validate that user is in correct position for exercise"""
        # Implementation would check if user is positioned correctly
        # for the selected exercise type
        return True

# Export all utility classes
__all__ = [
    'Config',
    'Logger', 
    'MathUtils', 
    'FileUtils', 
    'VideoUtils', 
    'CalibrationUtils', 
    'PerformanceMonitor',
    'ExerciseValidator'
]

# main_config.py - Run to test configuration settings


from utils import Logger, VideoUtils

def main():
    # Setup logging
    logger = Logger.setup_logging()
    logger.info(f"Starting {Config.APP_NAME} v{Config.APP_VERSION} by {Config.APP_AUTHOR}")

    # Show basic configuration
    print("\n=== Application Configuration ===")
    print(f"App Name       : {Config.APP_NAME}")
    print(f"Version        : {Config.APP_VERSION}")
    print(f"Author         : {Config.APP_AUTHOR}")
    print(f"Video Width    : {Config.VIDEO_WIDTH}")
    print(f"Video Height   : {Config.VIDEO_HEIGHT}")
    print(f"FPS            : {Config.VIDEO_FPS}")
    print(f"Camera Index   : {Config.CAMERA_INDEX}")
    print(f"Mirror Video   : {Config.MIRROR_VIDEO}")
    print(f"Database Path  : {Config.DATABASE_PATH}")
    print(f"Voice Enabled  : {Config.VOICE_ENABLED}")
    print("=================================\n")

    # Check available cameras
    cameras = VideoUtils.get_available_cameras()
    if cameras:
        print(f"✅ Available cameras: {cameras}")
    else:
        print("❌ No cameras detected")

    # Print threshold settings
    print("\n=== Exercise Thresholds ===")
    print("Squats :", Config.SQUAT_THRESHOLDS)
    print("Pushups:", Config.PUSHUP_THRESHOLDS)
    print("Lunges :", Config.LUNGE_THRESHOLDS)
    print("Planks :", Config.PLANK_THRESHOLDS)
    print("===========================\n")

    logger.info("Configuration test completed successfully.")

if __name__ == "__main__":
    main()
