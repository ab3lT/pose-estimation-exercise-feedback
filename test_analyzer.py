# test_analyzer.py
import cv2
import sys
from advanced_exercise_analyzer import AdvancedExerciseAnalyzer
from config import Config
from utils import Logger

# Setup logging
logger = Logger.setup_logging()

def main():
    # Initialize analyzer
    analyzer = AdvancedExerciseAnalyzer()
    analyzer.set_exercise_type("squats")  # Test with squats

    # Initialize camera
    cap = cv2.VideoCapture(Config.CAMERA_INDEX)
    if not cap.isOpened():
        logger.error(f"Failed to open camera with index {Config.CAMERA_INDEX}")
        print(f"Error: Cannot access camera with index {Config.CAMERA_INDEX}")
        sys.exit(1)
    
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.VIDEO_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.VIDEO_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, Config.VIDEO_FPS)
    logger.debug("Camera initialized")

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                logger.error("Failed to read frame")
                print("Error: Camera feed lost")
                break

            if Config.MIRROR_VIDEO:
                frame = cv2.flip(frame, 1)

            # Analyze frame
            frame = analyzer.analyze_frame(frame)

            # Display feedback
            cv2.putText(
                frame,
                analyzer.feedback_message,
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                analyzer.feedback_color,
                2
            )

            # Show frame
            cv2.imshow("Exercise Analyzer Test", frame)

            # Exit on 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    except Exception as e:
        logger.error(f"Error in test script: {str(e)}", exc_info=True)
        print(f"Error: {str(e)}")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        logger.debug("Camera released")

if __name__ == "__main__":
    main()