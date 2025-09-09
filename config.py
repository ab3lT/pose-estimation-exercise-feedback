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
