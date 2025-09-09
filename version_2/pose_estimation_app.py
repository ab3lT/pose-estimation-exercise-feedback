#!/usr/bin/env python3
"""
Pose Estimation for Exercise Feedback Application
Main Module - Desktop GUI Application

Features:
- Real-time pose estimation using MediaPipe
- Exercise form analysis (squats, push-ups, lunges, planks)
- Rep counting with accuracy tracking
- Professional PyQt5 GUI
- Voice feedback
- Session statistics and history
"""

import sys
import cv2
import numpy as np
import mediapipe as mp
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import sqlite3
import json
import pyttsx3
from datetime import datetime
import threading
import math
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

class PoseEstimator:
    """Handles MediaPipe pose estimation and exercise analysis"""
    
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=1,
            enable_segmentation=False,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
    def calculate_angle(self, a, b, c):
        """Calculate angle between three points"""
        a = np.array(a)
        b = np.array(b)
        c = np.array(c)
        
        radians = np.arctan2(c[1] - b[1], c[0] - b[0]) - np.arctan2(a[1] - b[1], a[0] - b[0])
        angle = np.abs(radians * 180.0 / np.pi)
        
        if angle > 180.0:
            angle = 360 - angle
            
        return angle
    
    def get_landmark_coords(self, landmarks, landmark_id, image_shape):
        """Get normalized coordinates of a landmark"""
        if landmarks.landmark:
            landmark = landmarks.landmark[landmark_id]
            return [landmark.x * image_shape[1], landmark.y * image_shape[0]]
        return None

class ExerciseAnalyzer:
    """Analyzes exercise form and counts repetitions"""
    
    def __init__(self):
        self.exercise_type = "squats"
        self.rep_count = 0
        self.correct_reps = 0
        self.incorrect_reps = 0
        self.rep_stage = "up"
        self.feedback_message = "Ready"
        self.feedback_color = (0, 255, 0)  # Green
        self.pose_estimator = PoseEstimator()
        
    def set_exercise_type(self, exercise_type):
        """Set the current exercise type"""
        self.exercise_type = exercise_type
        self.reset_counters()
        
    def reset_counters(self):
        """Reset all counters"""
        self.rep_count = 0
        self.correct_reps = 0
        self.incorrect_reps = 0
        self.rep_stage = "up"
        
    def analyze_squats(self, landmarks, image_shape):
        """Analyze squat form"""
        try:
            # Get key landmarks
            left_hip = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_HIP, image_shape)
            left_knee = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_KNEE, image_shape)
            left_ankle = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_ANKLE, image_shape)
            
            if not all([left_hip, left_knee, left_ankle]):
                return "Cannot detect pose", (255, 255, 0)
            
            # Calculate knee angle
            knee_angle = self.pose_estimator.calculate_angle(left_hip, left_knee, left_ankle)
            
            # Analyze form
            form_feedback = []
            is_correct_form = True
            
            # Check squat depth
            if knee_angle > 90 and self.rep_stage == "down":
                form_feedback.append("Go deeper!")
                is_correct_form = False
            
            # Rep counting logic
            if knee_angle > 160:
                self.rep_stage = "up"
            elif knee_angle < 90 and self.rep_stage == "up":
                self.rep_stage = "down"
                self.rep_count += 1
                if is_correct_form:
                    self.correct_reps += 1
                    form_feedback.append("Good rep!")
                else:
                    self.incorrect_reps += 1
            
            # Generate feedback
            if not form_feedback:
                if self.rep_stage == "down":
                    form_feedback.append("Good depth!")
                else:
                    form_feedback.append("Ready for squat")
            
            feedback_text = " | ".join(form_feedback)
            color = (0, 255, 0) if is_correct_form else (0, 0, 255)
            
            return feedback_text, color
            
        except Exception as e:
            return f"Analysis error: {str(e)}", (255, 255, 0)
    
    def analyze_pushups(self, landmarks, image_shape):
        """Analyze push-up form"""
        try:
            # Get key landmarks
            left_shoulder = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_SHOULDER, image_shape)
            left_elbow = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_ELBOW, image_shape)
            left_wrist = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_WRIST, image_shape)
            left_hip = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_HIP, image_shape)
            
            if not all([left_shoulder, left_elbow, left_wrist, left_hip]):
                return "Cannot detect pose", (255, 255, 0)
            
            # Calculate elbow angle
            elbow_angle = self.pose_estimator.calculate_angle(left_shoulder, left_elbow, left_wrist)
            
            # Calculate body alignment (shoulder to hip)
            body_angle = abs(left_shoulder[1] - left_hip[1])
            
            form_feedback = []
            is_correct_form = True
            
            # Check body alignment
            if body_angle > 50:
                form_feedback.append("Keep body straight!")
                is_correct_form = False
            
            # Check push-up depth
            if elbow_angle > 90 and self.rep_stage == "down":
                form_feedback.append("Go lower!")
                is_correct_form = False
            
            # Rep counting
            if elbow_angle > 160:
                self.rep_stage = "up"
            elif elbow_angle < 90 and self.rep_stage == "up":
                self.rep_stage = "down"
                self.rep_count += 1
                if is_correct_form:
                    self.correct_reps += 1
                    form_feedback.append("Perfect push-up!")
                else:
                    self.incorrect_reps += 1
            
            if not form_feedback:
                form_feedback.append("Good form!")
            
            feedback_text = " | ".join(form_feedback)
            color = (0, 255, 0) if is_correct_form else (0, 0, 255)
            
            return feedback_text, color
            
        except Exception as e:
            return f"Analysis error: {str(e)}", (255, 255, 0)
    
    def analyze_lunges(self, landmarks, image_shape):
        """Analyze lunge form"""
        try:
            # Get key landmarks for both legs
            left_hip = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_HIP, image_shape)
            left_knee = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_KNEE, image_shape)
            left_ankle = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_ANKLE, image_shape)
            
            if not all([left_hip, left_knee, left_ankle]):
                return "Cannot detect pose", (255, 255, 0)
            
            knee_angle = self.pose_estimator.calculate_angle(left_hip, left_knee, left_ankle)
            
            form_feedback = []
            is_correct_form = True
            
            # Check lunge depth
            if knee_angle > 100 and self.rep_stage == "down":
                form_feedback.append("Go deeper!")
                is_correct_form = False
            
            # Rep counting
            if knee_angle > 150:
                self.rep_stage = "up"
            elif knee_angle < 90 and self.rep_stage == "up":
                self.rep_stage = "down"
                self.rep_count += 1
                if is_correct_form:
                    self.correct_reps += 1
                    form_feedback.append("Great lunge!")
                else:
                    self.incorrect_reps += 1
            
            if not form_feedback:
                form_feedback.append("Good position!")
            
            feedback_text = " | ".join(form_feedback)
            color = (0, 255, 0) if is_correct_form else (0, 0, 255)
            
            return feedback_text, color
            
        except Exception as e:
            return f"Analysis error: {str(e)}", (255, 255, 0)
    
    def analyze_planks(self, landmarks, image_shape):
        """Analyze plank form"""
        try:
            # Get key landmarks
            left_shoulder = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_SHOULDER, image_shape)
            left_hip = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_HIP, image_shape)
            left_knee = self.pose_estimator.get_landmark_coords(landmarks, self.pose_estimator.mp_pose.PoseLandmark.LEFT_KNEE, image_shape)
            
            if not all([left_shoulder, left_hip, left_knee]):
                return "Cannot detect pose", (255, 255, 0)
            
            # Calculate body alignment
            body_angle = self.pose_estimator.calculate_angle(left_shoulder, left_hip, left_knee)
            
            form_feedback = []
            is_correct_form = True
            
            # Check plank alignment
            if body_angle < 160 or body_angle > 200:
                form_feedback.append("Keep body straight!")
                is_correct_form = False
            else:
                form_feedback.append("Perfect plank!")
            
            feedback_text = " | ".join(form_feedback)
            color = (0, 255, 0) if is_correct_form else (0, 0, 255)
            
            return feedback_text, color
            
        except Exception as e:
            return f"Analysis error: {str(e)}", (255, 255, 0)
    
    def analyze_frame(self, frame):
        """Main analysis function for each frame"""
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.pose_estimator.pose.process(rgb_frame)
        
        if results.pose_landmarks:
            # Draw pose landmarks
            self.pose_estimator.mp_drawing.draw_landmarks(
                frame, 
                results.pose_landmarks, 
                self.pose_estimator.mp_pose.POSE_CONNECTIONS,
                landmark_drawing_spec=self.pose_estimator.mp_drawing_styles.get_default_pose_landmarks_style()
            )
            
            # Analyze based on exercise type
            if self.exercise_type == "squats":
                self.feedback_message, self.feedback_color = self.analyze_squats(results.pose_landmarks, frame.shape)
            elif self.exercise_type == "pushups":
                self.feedback_message, self.feedback_color = self.analyze_pushups(results.pose_landmarks, frame.shape)
            elif self.exercise_type == "lunges":
                self.feedback_message, self.feedback_color = self.analyze_lunges(results.pose_landmarks, frame.shape)
            elif self.exercise_type == "planks":
                self.feedback_message, self.feedback_color = self.analyze_planks(results.pose_landmarks, frame.shape)
        else:
            self.feedback_message = "No pose detected"
            self.feedback_color = (255, 255, 0)
        
        return frame

class VoiceFeedback:
    """Handles text-to-speech feedback"""
    
    def __init__(self):
        self.engine = pyttsx3.init()
        self.engine.setProperty('rate', 150)
        self.last_feedback = ""
        
    def speak(self, text):
        """Speak the feedback text (non-blocking)"""
        if text != self.last_feedback:
            self.last_feedback = text
            threading.Thread(target=self._speak_thread, args=(text,), daemon=True).start()
    
    def _speak_thread(self, text):
        """Thread function for speaking"""
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except:
            pass  # Ignore TTS errors

class DatabaseManager:
    """Handles SQLite database operations for workout history"""
    
    def __init__(self, db_path="workout_history.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS workouts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT,
                exercise_type TEXT,
                total_reps INTEGER,
                correct_reps INTEGER,
                incorrect_reps INTEGER,
                accuracy REAL,
                duration REAL
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_workout(self, exercise_type, total_reps, correct_reps, incorrect_reps, duration):
        """Save workout session to database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        accuracy = (correct_reps / total_reps * 100) if total_reps > 0 else 0
        
        cursor.execute('''
            INSERT INTO workouts (date, exercise_type, total_reps, correct_reps, incorrect_reps, accuracy, duration)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (datetime.now().isoformat(), exercise_type, total_reps, correct_reps, incorrect_reps, accuracy, duration))
        
        conn.commit()
        conn.close()
    
    def get_workout_history(self, days=30):
        """Get workout history for the last N days"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM workouts 
            WHERE date > datetime('now', '-{} days')
            ORDER BY date DESC
        '''.format(days))
        
        results = cursor.fetchall()
        conn.close()
        
        return results

class StatisticsWidget(QWidget):
    """Widget for displaying workout statistics"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Create matplotlib figure
        self.figure = Figure(figsize=(8, 6))
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas)
        
        self.setLayout(layout)
    
    def update_statistics(self, analyzer):
        """Update statistics display"""
        self.figure.clear()
        
        # Create subplots
        ax1 = self.figure.add_subplot(221)
        ax2 = self.figure.add_subplot(222)
        ax3 = self.figure.add_subplot(223)
        ax4 = self.figure.add_subplot(224)
        
        # Rep count pie chart
        if analyzer.rep_count > 0:
            labels = ['Correct', 'Incorrect']
            sizes = [analyzer.correct_reps, analyzer.incorrect_reps]
            colors = ['#2ecc71', '#e74c3c']
            ax1.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%')
            ax1.set_title('Rep Accuracy')
        else:
            ax1.text(0.5, 0.5, 'No reps yet', ha='center', va='center')
            ax1.set_title('Rep Accuracy')
        
        # Rep count bar chart
        categories = ['Total', 'Correct', 'Incorrect']
        values = [analyzer.rep_count, analyzer.correct_reps, analyzer.incorrect_reps]
        colors = ['#3498db', '#2ecc71', '#e74c3c']
        ax2.bar(categories, values, color=colors)
        ax2.set_title('Rep Count')
        ax2.set_ylabel('Number of Reps')
        
        # Accuracy percentage
        accuracy = (analyzer.correct_reps / analyzer.rep_count * 100) if analyzer.rep_count > 0 else 0
        ax3.text(0.5, 0.5, f'{accuracy:.1f}%', ha='center', va='center', fontsize=24, fontweight='bold')
        ax3.set_title('Current Accuracy')
        ax3.set_xlim(0, 1)
        ax3.set_ylim(0, 1)
        ax3.axis('off')
        
        # Exercise type
        ax4.text(0.5, 0.5, analyzer.exercise_type.title(), ha='center', va='center', fontsize=20, fontweight='bold')
        ax4.set_title('Exercise Type')
        ax4.set_xlim(0, 1)
        ax4.set_ylim(0, 1)
        ax4.axis('off')
        
        self.figure.tight_layout()
        self.canvas.draw()

class VideoThread(QThread):
    """Thread for video processing"""
    change_pixmap_signal = pyqtSignal(np.ndarray)
    
    def __init__(self, analyzer):
        super().__init__()
        self.analyzer = analyzer
        self._run_flag = True
    
    def run(self):
        """Main video processing loop"""
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        while self._run_flag:
            ret, frame = cap.read()
            if ret:
                # Flip frame horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Process frame
                processed_frame = self.analyzer.analyze_frame(frame)
                
                # Add feedback text overlay
                cv2.putText(processed_frame, self.analyzer.feedback_message, 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 
                           self.analyzer.feedback_color, 2)
                
                # Add rep counter
                cv2.putText(processed_frame, f"Reps: {self.analyzer.rep_count}", 
                           (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 
                           (255, 255, 255), 2)
                
                cv2.putText(processed_frame, f"Correct: {self.analyzer.correct_reps}", 
                           (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 
                           (0, 255, 0), 2)
                
                cv2.putText(processed_frame, f"Incorrect: {self.analyzer.incorrect_reps}", 
                           (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 
                           (0, 0, 255), 2)
                
                self.change_pixmap_signal.emit(processed_frame)
        
        cap.release()
    
    def stop(self):
        """Stop the video thread"""
        self._run_flag = False
        self.wait()

class MainWindow(QMainWindow):
    """Main application window"""
    
    def __init__(self):
        super().__init__()
        self.analyzer = ExerciseAnalyzer()
        self.voice_feedback = VoiceFeedback()
        self.db_manager = DatabaseManager()
        self.session_start_time = None
        
        self.init_ui()
        self.start_video_thread()
        
    def init_ui(self):
        """Initialize user interface"""
        self.setWindowTitle("AI Fitness Trainer - Pose Estimation Exercise Feedback")
        self.setGeometry(100, 100, 1200, 800)
        
        # Central widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Main layout
        main_layout = QHBoxLayout(central_widget)
        
        # Left panel for video and controls
        left_panel = QVBoxLayout()
        
        # Video display
        self.video_label = QLabel()
        self.video_label.setMinimumSize(640, 480)
        self.video_label.setStyleSheet("border: 2px solid black")
        left_panel.addWidget(self.video_label)
        
        # Control panel
        control_panel = self.create_control_panel()
        left_panel.addWidget(control_panel)
        
        # Right panel for statistics
        self.stats_widget = StatisticsWidget()
        
        # Add panels to main layout
        main_layout.addLayout(left_panel, 2)
        main_layout.addWidget(self.stats_widget, 1)
        
        # Status bar
        self.statusBar().showMessage("Ready - Select an exercise to begin")
        
        # Update timer
        self.update_timer = QTimer()
        self.update_timer.timeout.connect(self.update_display)
        self.update_timer.start(1000)  # Update every second
    
    def create_control_panel(self):
        """Create control panel with buttons and options"""
        panel = QGroupBox("Exercise Controls")
        layout = QVBoxLayout()
        
        # Exercise selector
        exercise_layout = QHBoxLayout()
        exercise_layout.addWidget(QLabel("Exercise:"))
        
        self.exercise_combo = QComboBox()
        self.exercise_combo.addItems(["squats", "pushups", "lunges", "planks"])
        self.exercise_combo.currentTextChanged.connect(self.change_exercise)
        exercise_layout.addWidget(self.exercise_combo)
        
        layout.addLayout(exercise_layout)
        
        # Control buttons
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("Start Session")
        self.start_btn.clicked.connect(self.start_session)
        button_layout.addWidget(self.start_btn)
        
        self.reset_btn = QPushButton("Reset Counters")
        self.reset_btn.clicked.connect(self.reset_counters)
        button_layout.addWidget(self.reset_btn)
        
        self.save_btn = QPushButton("Save Session")
        self.save_btn.clicked.connect(self.save_session)
        button_layout.addWidget(self.save_btn)
        
        layout.addLayout(button_layout)
        
        # Voice feedback toggle
        self.voice_checkbox = QCheckBox("Enable Voice Feedback")
        self.voice_checkbox.setChecked(True)
        layout.addWidget(self.voice_checkbox)
        
        # Session info
        self.session_info = QLabel("Session: Not Started")
        layout.addWidget(self.session_info)
        
        panel.setLayout(layout)
        return panel
    
    def start_video_thread(self):
        """Start the video processing thread"""
        self.video_thread = VideoThread(self.analyzer)
        self.video_thread.change_pixmap_signal.connect(self.update_image)
        self.video_thread.start()
    
    def update_image(self, cv_img):
        """Update the video display"""
        qt_img = self.convert_cv_qt(cv_img)
        self.video_label.setPixmap(qt_img)
        
        # Voice feedback
        if self.voice_checkbox.isChecked():
            if "Good rep!" in self.analyzer.feedback_message or "Perfect" in self.analyzer.feedback_message:
                self.voice_feedback.speak("Good!")
            elif "Fix" in self.analyzer.feedback_message or "Go" in self.analyzer.feedback_message:
                self.voice_feedback.speak("Fix your form")
    
    def convert_cv_qt(self, cv_img):
        """Convert OpenCV image to Qt format"""
        rgb_image = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        h, w, ch = rgb_image.shape
        bytes_per_line = ch * w
        convert_to_Qt_format = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        p = convert_to_Qt_format.scaled(640, 480, Qt.KeepAspectRatio)
        return QPixmap.fromImage(p)
    
    def change_exercise(self, exercise_type):
        """Change the exercise type"""
        self.analyzer.set_exercise_type(exercise_type)
        self.statusBar().showMessage(f"Exercise changed to: {exercise_type.title()}")
    
    def start_session(self):
        """Start a new workout session"""
        self.session_start_time = datetime.now()
        self.analyzer.reset_counters()
        self.start_btn.setEnabled(False)
        self.statusBar().showMessage("Session started!")
        QTimer.singleShot(3000, lambda: self.start_btn.setEnabled(True))  # Re-enable after 3 seconds
    
    def reset_counters(self):
        """Reset all counters"""
        self.analyzer.reset_counters()
        self.statusBar().showMessage("Counters reset")
    
    def save_session(self):
        """Save the current session to database"""
        if self.session_start_time and self.analyzer.rep_count > 0:
            duration = (datetime.now() - self.session_start_time).total_seconds() / 60  # minutes
            
            self.db_manager.save_workout(
                self.analyzer.exercise_type,
                self.analyzer.rep_count,
                self.analyzer.correct_reps,
                self.analyzer.incorrect_reps,
                duration
            )
            
            self.statusBar().showMessage("Session saved!")
            QMessageBox.information(self, "Session Saved", 
                                   f"Workout saved successfully!\n"
                                   f"Exercise: {self.analyzer.exercise_type.title()}\n"
                                   f"Total Reps: {self.analyzer.rep_count}\n"
                                   f"Accuracy: {(self.analyzer.correct_reps/self.analyzer.rep_count*100):.1f}%")
        else:
            QMessageBox.warning(self, "Cannot Save", "No session data to save!")
    
    def update_display(self):
        """Update statistics display"""
        self.stats_widget.update_statistics(self.analyzer)
        
        # Update session info
        if self.session_start_time:
            duration = datetime.now() - self.session_start_time
            minutes = int(duration.total_seconds() // 60)
            seconds = int(duration.total_seconds() % 60)
            self.session_info.setText(f"Session: {minutes:02d}:{seconds:02d}")
        else:
            self.session_info.setText("Session: Not Started")
    
    def closeEvent(self, event):
        """Handle application close"""
        if hasattr(self, 'video_thread'):
            self.video_thread.stop()
        event.accept()

def main():
    """Main application entry point"""
    app = QApplication(sys.argv)
    app.setApplicationName("AI Fitness Trainer")
    app.setOrganizationName("PoseEstimation Solutions")
    
    # Set application icon and style
    app.setStyle('Fusion')
    
    # Create and show main window
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()