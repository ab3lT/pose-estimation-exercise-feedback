# # main.py
# """
# AI Fitness Trainer - Pose Estimation for Exercise Feedback
# Detects posture in squats, push-ups, etc. and gives real-time feedback.
# Counts correct and incorrect repetitions.
# """

# import cv2
# import mediapipe as mp
# from datetime import datetime
# from config import Config
# from utils import Logger, VideoUtils, MathUtils, ExerciseValidator, PerformanceMonitor


# def analyze_squat(landmarks, width, height):
#     """Analyze squat form using knee and hip angles"""
#     try:
#         # Get keypoints
#         hip = [landmarks[24][0], landmarks[24][1]]  # Right hip
#         knee = [landmarks[26][0], landmarks[26][1]]  # Right knee
#         ankle = [landmarks[28][0], landmarks[28][1]]  # Right ankle

#         # Calculate angle
#         angle = MathUtils.calculate_angle_3d(hip, knee, ankle)

#         feedback = ""
#         correct = False

#         if angle > 160:
#             feedback = "Stand straight"
#         elif 70 < angle <= 100:
#             feedback = "Good squat!"
#             correct = True
#         elif angle <= 70:
#             feedback = "Too low! Avoid over-squatting"
#         else:
#             feedback = "Squat deeper"

#         return angle, feedback, correct
#     except Exception as e:
#         return None, f"Error: {e}", False


# def run_app():
#     logger = Logger.setup_logging()
#     logger.info("Starting AI Fitness Trainer...")

#     # Mediapipe setup
#     mp_pose = mp.solutions.pose
#     mp_drawing = mp.solutions.drawing_utils

#     cap = cv2.VideoCapture(0)
#     VideoUtils.optimize_camera_settings(cap)

#     performance_monitor = PerformanceMonitor()
#     correct_count, incorrect_count = 0, 0
#     stage = None

#     with mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5) as pose:
#         while cap.isOpened():
#             start_time = datetime.now()
#             ret, frame = cap.read()
#             if not ret:
#                 logger.error("Failed to capture frame")
#                 break

#             # Convert color
#             image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
#             image.flags.writeable = False
#             results = pose.process(image)

#             # Revert to BGR for OpenCV
#             image.flags.writeable = True
#             image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)

#             # Draw landmarks and analyze
#             if results.pose_landmarks and ExerciseValidator.validate_pose_landmarks(results.pose_landmarks):
#                 mp_drawing.draw_landmarks(
#                     image,
#                     results.pose_landmarks,
#                     mp_pose.POSE_CONNECTIONS
#                 )

#                 h, w, _ = image.shape
#                 landmarks = MathUtils.normalize_coordinates(results.pose_landmarks.landmark, w, h)

#                 angle, feedback, correct = analyze_squat(landmarks, w, h)

#                 if angle:
#                     cv2.putText(image, f"Angle: {int(angle)} deg", (50, 50),
#                                 cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 2)

#                     # Count reps
#                     if angle > 160:
#                         stage = "up"
#                     if stage == "up" and 70 < angle <= 100:
#                         stage = "down"
#                         if correct:
#                             correct_count += 1
#                         else:
#                             incorrect_count += 1

#                 cv2.putText(image, feedback, (50, 100),
#                             cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0) if correct else (0, 0, 255), 2)

#             # Display counts
#             cv2.putText(image, f"Correct: {correct_count}", (50, 150),
#                         cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
#             cv2.putText(image, f"Incorrect: {incorrect_count}", (50, 200),
#                         cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)

#             # FPS monitor
#             fps = performance_monitor.update_fps()
#             if fps:
#                 cv2.putText(image, f"FPS: {int(fps)}", (50, 250),
#                             cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)

#             cv2.imshow("AI Fitness Trainer", image)

#             if cv2.waitKey(10) & 0xFF == ord("q"):
#                 break

#             performance_monitor.record_frame_time(start_time)

#     cap.release()
#     cv2.destroyAllWindows()
#     logger.info("Application closed.")


# if __name__ == "__main__":
#     run_app()
"""
AI Fitness Trainer - Main Application
Pose Estimation for Exercise Feedback with Real-Time Posture Correction and Rep Counting
"""

import sys
import cv2
import numpy as np
from PyQt5 import QtWidgets, QtCore, QtGui
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QImage, QPixmap, QFont
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QLabel, QPushButton, QComboBox, 
                             QGroupBox, QTextEdit, QProgressBar, QTabWidget)

from advanced_exercise_analyzer import AdvancedExerciseAnalyzer
from config import Config
from utils import Logger, VideoUtils

class VideoWidget(QWidget):
    """Widget to display the video feed"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(640, 480)
        self.image_label = QLabel(self)
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setStyleSheet("background-color: black;")
        
        layout = QVBoxLayout()
        layout.addWidget(self.image_label)
        self.setLayout(layout)
    
    def update_image(self, image):
        """Update the video frame"""
        height, width, channel = image.shape
        bytes_per_line = 3 * width
        q_img = QImage(image.data, width, height, bytes_per_line, QImage.Format_RGB888)
        pixmap = QPixmap.fromImage(q_img)
        self.image_label.setPixmap(pixmap.scaled(
            self.image_label.width(), 
            self.image_label.height(),
            Qt.KeepAspectRatio
        ))

class StatsWidget(QWidget):
    """Widget to display exercise statistics"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Exercise selector
        exercise_group = QGroupBox("Exercise Selection")
        exercise_layout = QVBoxLayout()
        self.exercise_combo = QComboBox()
        self.exercise_combo.addItems(["Squats", "Pushups", "Lunges", "Planks"])
        exercise_layout.addWidget(self.exercise_combo)
        exercise_group.setLayout(exercise_layout)
        
        # Stats display
        stats_group = QGroupBox("Statistics")
        stats_layout = QVBoxLayout()
        
        self.total_reps_label = QLabel("Total Reps: 0")
        self.correct_reps_label = QLabel("Correct Reps: 0")
        self.incorrect_reps_label = QLabel("Incorrect Reps: 0")
        self.accuracy_label = QLabel("Accuracy: 0%")
        
        stats_layout.addWidget(self.total_reps_label)
        stats_layout.addWidget(self.correct_reps_label)
        stats_layout.addWidget(self.incorrect_reps_label)
        stats_layout.addWidget(self.accuracy_label)
        
        stats_group.setLayout(stats_layout)
        
        # Progress bar
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("Session Progress: %p%")
        
        layout.addWidget(exercise_group)
        layout.addWidget(stats_group)
        layout.addWidget(self.progress_bar)
        self.setLayout(layout)
    
    def update_stats(self, total_reps, correct_reps, incorrect_reps, accuracy):
        """Update the statistics display"""
        self.total_reps_label.setText(f"Total Reps: {total_reps}")
        self.correct_reps_label.setText(f"Correct Reps: {correct_reps}")
        self.incorrect_reps_label.setText(f"Incorrect Reps: {incorrect_reps}")
        self.accuracy_label.setText(f"Accuracy: {accuracy:.1f}%")
        self.progress_bar.setValue(min(100, total_reps * 10))  # Simple progress

class FeedbackWidget(QWidget):
    """Widget to display real-time feedback"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        self.feedback_text = QTextEdit()
        self.feedback_text.setReadOnly(True)
        self.feedback_text.setMaximumHeight(150)
        
        layout.addWidget(QLabel("Real-time Feedback:"))
        layout.addWidget(self.feedback_text)
        self.setLayout(layout)
    
    def update_feedback(self, message, color):
        """Update the feedback display"""
        # Set text color based on feedback type
        if color == Config.FEEDBACK_COLORS['good']:
            color_str = "green"
        elif color == Config.FEEDBACK_COLORS['error']:
            color_str = "red"
        elif color == Config.FEEDBACK_COLORS['warning']:
            color_str = "orange"
        else:
            color_str = "black"
        
        self.feedback_text.setText(f'<font color="{color_str}">{message}</font>')

class MainWindow(QMainWindow):
    """Main application window"""
    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"{Config.APP_NAME} v{Config.APP_VERSION}")
        self.setGeometry(100, 100, Config.WINDOW_WIDTH, Config.WINDOW_HEIGHT)
        
        # Initialize components
        self.analyzer = AdvancedExerciseAnalyzer()
        self.cap = None
        self.timer = QTimer()
        
        self.init_ui()
        self.setup_camera()
        self.setup_connections()
    
    def init_ui(self):
        """Initialize the user interface"""
        central_widget = QWidget()
        main_layout = QHBoxLayout()
        
        # Left side - video and feedback
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        
        self.video_widget = VideoWidget()
        self.feedback_widget = FeedbackWidget()
        
        left_layout.addWidget(self.video_widget)
        left_layout.addWidget(self.feedback_widget)
        left_widget.setLayout(left_layout)
        
        # Right side - controls and stats
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        
        self.stats_widget = StatsWidget()
        
        # Control buttons
        control_group = QGroupBox("Controls")
        control_layout = QVBoxLayout()
        
        self.start_button = QPushButton("Start")
        self.stop_button = QPushButton("Stop")
        self.stop_button.setEnabled(False)
        self.calibrate_button = QPushButton("Calibrate")
        self.reset_button = QPushButton("Reset Counters")
        
        control_layout.addWidget(self.start_button)
        control_layout.addWidget(self.stop_button)
        control_layout.addWidget(self.calibrate_button)
        control_layout.addWidget(self.reset_button)
        control_group.setLayout(control_layout)
        
        right_layout.addWidget(self.stats_widget)
        right_layout.addWidget(control_group)
        right_widget.setLayout(right_layout)
        
        # Add to main layout
        main_layout.addWidget(left_widget, 70)  # 70% width
        main_layout.addWidget(right_widget, 30)  # 30% width
        
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
    
    def setup_camera(self):
        """Setup the camera capture"""
        try:
            self.cap = cv2.VideoCapture(Config.CAMERA_INDEX)
            if not self.cap.isOpened():
                raise Exception("Cannot open camera")
                
            # Set camera properties
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, Config.VIDEO_WIDTH)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, Config.VIDEO_HEIGHT)
            self.cap.set(cv2.CAP_PROP_FPS, Config.VIDEO_FPS)
            
        except Exception as e:
            QtWidgets.QMessageBox.critical(self, "Camera Error", f"Failed to initialize camera: {str(e)}")
    
    def setup_connections(self):
        """Setup signal connections"""
        self.timer.timeout.connect(self.update_frame)
        self.start_button.clicked.connect(self.start_analysis)
        self.stop_button.clicked.connect(self.stop_analysis)
        self.calibrate_button.clicked.connect(self.calibrate_user)
        self.reset_button.clicked.connect(self.reset_counters)
        self.stats_widget.exercise_combo.currentTextChanged.connect(self.change_exercise)
    
    def start_analysis(self):
        """Start the analysis process"""
        if self.cap and self.cap.isOpened():
            self.timer.start(Config.UPDATE_INTERVAL)
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
    
    def stop_analysis(self):
        """Stop the analysis process"""
        self.timer.stop()
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
    
    def calibrate_user(self):
        """Calibrate the user's body proportions"""
        # This would need a more sophisticated implementation
        # For now, we'll just set a flag
        self.analyzer.user_calibrated = True
        self.feedback_widget.update_feedback("User calibration started. Please perform a few reps.", Config.FEEDBACK_COLORS['neutral'])
    
    def reset_counters(self):
        """Reset all counters"""
        self.analyzer.reset_counters()
        self.update_stats_display()
        self.feedback_widget.update_feedback("Counters reset. Ready to start.", Config.FEEDBACK_COLORS['neutral'])
    
    def change_exercise(self, exercise_name):
        """Change the current exercise"""
        exercise_lower = exercise_name.lower()
        self.analyzer.set_exercise_type(exercise_lower)
        self.reset_counters()
        self.feedback_widget.update_feedback(f"Switched to {exercise_name}. Ready to start.", Config.FEEDBACK_COLORS['neutral'])
    
    def update_frame(self):
        """Update the video frame and perform analysis"""
        if self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if ret:
                # Mirror the frame if configured
                if Config.MIRROR_VIDEO:
                    frame = cv2.flip(frame, 1)
                
                # Analyze the frame
                analyzed_frame = self.analyzer.analyze_frame(frame)
                
                # Convert BGR to RGB for display
                rgb_frame = cv2.cvtColor(analyzed_frame, cv2.COLOR_BGR2RGB)
                
                # Update video widget
                self.video_widget.update_image(rgb_frame)
                
                # Update feedback widget
                self.feedback_widget.update_feedback(
                    self.analyzer.feedback_message, 
                    self.analyzer.feedback_color
                )
                
                # Update stats
                self.update_stats_display()
    
    def update_stats_display(self):
        """Update the statistics display"""
        accuracy = (self.analyzer.correct_reps / self.analyzer.rep_count * 100) if self.analyzer.rep_count > 0 else 0
        self.stats_widget.update_stats(
            self.analyzer.rep_count,
            self.analyzer.correct_reps,
            self.analyzer.incorrect_reps,
            accuracy
        )
    
    def closeEvent(self, event):
        """Handle application close"""
        if self.cap and self.cap.isOpened():
            self.cap.release()
        event.accept()

def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    
    # Set application style
    app.setStyle('Fusion')
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    # Run the application
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()