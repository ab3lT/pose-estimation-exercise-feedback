# test_camera.py
import cv2
import logging
import sys
from config import Config

# Setup logging
logging.basicConfig(
    level=logging.DEBUG,
    filename=f"camera_test_{Config.APP_NAME.replace(' ', '_')}.log",
    filemode="w",
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger()

try:
    logger.debug(f"Opening camera with index {Config.CAMERA_INDEX}...")
    cap = cv2.VideoCapture(Config.CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.VIDEO_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.VIDEO_HEIGHT)
    cap.set(cv2.CAP_PROP_FPS, Config.VIDEO_FPS)
    if not cap.isOpened():
        logger.error(f"Failed to open camera with index {Config.CAMERA_INDEX}")
        raise Exception("Camera not accessible")
    
    logger.debug("Camera opened successfully")
    while True:
        ret, frame = cap.read()
        if not ret:
            logger.error("Failed to read frame")
            break
        if Config.MIRROR_VIDEO:
            frame = cv2.flip(frame, 1)
        cv2.imshow("Camera Test", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    cap.release()
    cv2.destroyAllWindows()
    logger.debug("Camera released")
except Exception as e:
    logger.error(f"Camera test failed: {str(e)}", exc_info=True)
    sys.exit(1)