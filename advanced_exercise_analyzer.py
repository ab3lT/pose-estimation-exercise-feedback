# advanced_exercise_analyzer.py - Enhanced exercise analysis with better algorithms
"""
Advanced Exercise Analyzer with improved form detection, 
personalized calibration, and more accurate rep counting.
"""

import numpy as np
import cv2
import mediapipe as mp
from collections import deque
from datetime import datetime
import math
from config import Config
from utils import MathUtils, Logger

class AdvancedExerciseAnalyzer:
    """Enhanced exercise analyzer with advanced algorithms"""
    
    def __init__(self):
        self.exercise_type = "squats"
        self.rep_count = 0
        self.correct_reps = 0
        self.incorrect_reps = 0
        self.rep_stage = "up"
        self.feedback_message = "Ready"
        self.feedback_color = Config.FEEDBACK_COLORS['neutral']
        
        # Advanced tracking
        self.angle_history = deque(maxlen=30)  # Store last 30 angle measurements
        self.position_history = deque(maxlen=10)  # Store last 10 positions
        self.form_violations = []
        self.session_start_time = None
        self.hold_timer = 0  # For plank exercise
        
        # Calibration data
        self.user_calibrated = False
        self.user_proportions = {}
        self.adaptive_thresholds = {}
        
        # Setup MediaPipe
        self.mp_pose = mp.solutions.pose
        self.pose = self.mp_pose.Pose(
            static_image_mode=False,
            model_complexity=Config.POSE_MODEL_COMPLEXITY,
            enable_segmentation=False,
            min_detection_confidence=Config.POSE_DETECTION_CONFIDENCE,
            min_tracking_confidence=Config.POSE_TRACKING_CONFIDENCE
        )
        self.mp_drawing = mp.solutions.drawing_utils
        self.mp_drawing_styles = mp.solutions.drawing_styles
        
        # Initialize logger
        self.logger = Logger.setup_logging()
    
    def set_exercise_type(self, exercise_type):
        """Set the current exercise type with enhanced initialization"""
        self.exercise_type = exercise_type
        self.reset_counters()
        self.load_exercise_specific_settings()
        self.logger.info(f"Exercise type changed to: {exercise_type}")
    
    def load_exercise_specific_settings(self):
        """Load exercise-specific settings and thresholds"""
        if self.exercise_type == "squats":
            self.adaptive_thresholds = Config.SQUAT_THRESHOLDS.copy()
        elif self.exercise_type == "pushups":
            self.adaptive_thresholds = Config.PUSHUP_THRESHOLDS.copy()
        elif self.exercise_type == "lunges":
            self.adaptive_thresholds = Config.LUNGE_THRESHOLDS.copy()
        elif self.exercise_type == "planks":
            self.adaptive_thresholds = Config.PLANK_THRESHOLDS.copy()
    
    def reset_counters(self):
        """Reset all counters and tracking data"""
        self.rep_count = 0
        self.correct_reps = 0
        self.incorrect_reps = 0
        self.rep_stage = "up"
        self.angle_history.clear()
        self.position_history.clear()
        self.form_violations.clear()
        self.hold_timer = 0
        self.session_start_time = datetime.now()
    
    def calibrate_user(self, landmarks_sequence):
        """Calibrate thresholds based on user's body proportions"""
        if len(landmarks_sequence) < Config.CALIBRATION_SAMPLES:
            return False
        
        try:
            # Calculate user-specific proportions
            self.user_proportions = self._calculate_body_proportions(landmarks_sequence)
            
            # Adapt thresholds based on proportions
            self._adapt_thresholds_to_user()
            
            self.user_calibrated = True
            self.logger.info("User calibration completed successfully")
            return True
            
        except Exception as e:
            self.logger.error(f"User calibration failed: {e}")
            return False
    
    def _calculate_body_proportions(self, landmarks_sequence):
        """Calculate user's body proportions from landmark sequence"""
        proportions = {
            'torso_length': [],
            'arm_length': [],
            'leg_length': [],
            'shoulder_width': []
        }
        
        for landmarks in landmarks_sequence:
            if not landmarks.landmark:
                continue
            
            # Get key landmarks
            left_shoulder = [landmarks.landmark[11].x, landmarks.landmark[11].y]
            right_shoulder = [landmarks.landmark[12].x, landmarks.landmark[12].y]
            left_hip = [landmarks.landmark[23].x, landmarks.landmark[23].y]
            right_hip = [landmarks.landmark[24].x, landmarks.landmark[24].y]
            left_ankle = [landmarks.landmark[27].x, landmarks.landmark[27].y]
            left_wrist = [landmarks.landmark[15].x, landmarks.landmark[15].y]
            
            # Calculate proportions
            torso_length = MathUtils.calculate_distance(
                [(left_shoulder[0] + right_shoulder[0])/2, (left_shoulder[1] + right_shoulder[1])/2],
                [(left_hip[0] + right_hip[0])/2, (left_hip[1] + right_hip[1])/2]
            )
            
            arm_length = MathUtils.calculate_distance(left_shoulder, left_wrist)
            leg_length = MathUtils.calculate_distance(left_hip, left_ankle)
            shoulder_width = MathUtils.calculate_distance(left_shoulder, right_shoulder)
            
            proportions['torso_length'].append(torso_length)
            proportions['arm_length'].append(arm_length)
            proportions['leg_length'].append(leg_length)
            proportions['shoulder_width'].append(shoulder_width)
        
        # Return averaged proportions
        return {key: np.mean(values) for key, values in proportions.items() if values}
    
    def _adapt_thresholds_to_user(self):
        """Adapt exercise thresholds based on user proportions"""
        if not self.user_proportions:
            return
        
        # Adaptation factors based on body proportions
        torso_factor = self.user_proportions.get('torso_length', 0.2) / 0.2  # Normalize to average
        arm_factor = self.user_proportions.get('arm_length', 0.25) / 0.25
        leg_factor = self.user_proportions.get('leg_length', 0.4) / 0.4
        
        # Adapt thresholds based on exercise type
        if self.exercise_type == "squats":
            # Taller people might need slightly different thresholds
            self.adaptive_thresholds['good_depth_angle'] *= (1 + (leg_factor - 1) * 0.1)
            
        elif self.exercise_type == "pushups":
            # Longer arms might affect push-up depth requirements
            self.adaptive_thresholds['good_depth_angle'] *= (1 + (arm_factor - 1) * 0.1)
            
        self.logger.info(f"Thresholds adapted for user proportions: {self.adaptive_thresholds}")
    
    def get_landmark_coords(self, landmarks, landmark_id, image_shape):
        """Get normalized coordinates of a landmark with error handling"""
        try:
            if landmarks.landmark and landmark_id < len(landmarks.landmark):
                landmark = landmarks.landmark[landmark_id]
                if landmark.visibility > 0.5:  # Only return if visible enough
                    return [
                        landmark.x * image_shape[1], 
                        landmark.y * image_shape[0],
                        landmark.z if hasattr(landmark, 'z') else 0
                    ]
        except Exception as e:
            self.logger.warning(f"Error getting landmark {landmark_id}: {e}")
        return None
    
    def calculate_angle_with_smoothing(self, a, b, c):
        """Calculate angle with smoothing for stability"""
        if not all([a, b, c]):
            return None
        
        angle = MathUtils.calculate_angle_3d(a, b, c)
        self.angle_history.append(angle)
        
        # Apply smoothing
        smoothed_angle = MathUtils.smooth_angle(list(self.angle_history))
        return smoothed_angle
    
    def analyze_advanced_squats(self, landmarks, image_shape):
        """Advanced squat analysis with multiple form checks"""
        try:
            # Get key landmarks
            left_hip = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_HIP, image_shape)
            left_knee = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_KNEE, image_shape)
            left_ankle = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_ANKLE, image_shape)
            right_hip = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.RIGHT_HIP, image_shape)
            right_knee = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.RIGHT_KNEE, image_shape)
            left_shoulder = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_SHOULDER, image_shape)
            
            if not all([left_hip, left_knee, left_ankle, right_hip, right_knee]):
                return "Cannot detect full pose", Config.FEEDBACK_COLORS['warning']
            
            # Calculate angles
            left_knee_angle = self.calculate_angle_with_smoothing(left_hip, left_knee, left_ankle)
            right_knee_angle = self.calculate_angle_with_smoothing(right_hip, right_knee, 
                                self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.RIGHT_ANKLE, image_shape))
            
            if not all([left_knee_angle, right_knee_angle]):
                return "Calculating angles...", Config.FEEDBACK_COLORS['warning']
            
            # Average knee angle for symmetry
            avg_knee_angle = (left_knee_angle + right_knee_angle) / 2
            
            # Advanced form analysis
            form_feedback = []
            form_violations = []
            is_correct_form = True
            
            # Check squat depth
            depth_threshold = self.adaptive_thresholds['good_depth_angle']
            if avg_knee_angle > depth_threshold and self.rep_stage == "down":
                form_feedback.append("Go deeper!")
                form_violations.append("insufficient_depth")
                is_correct_form = False
            
            # Check knee alignment (knees shouldn't cave inward)
            knee_distance = abs(left_knee[0] - right_knee[0])
            hip_distance = abs(left_hip[0] - right_hip[0])
            knee_ratio = knee_distance / hip_distance if hip_distance > 0 else 1
            
            if knee_ratio < 0.8:  # Knees too close together
                form_feedback.append("Keep knees aligned!")
                form_violations.append("knee_valgus")
                is_correct_form = False
            
            # Check back posture (simplified)
            if left_shoulder and left_hip:
                back_angle = abs(left_shoulder[0] - left_hip[0])
                if back_angle > 50:  # Leaning too far forward
                    form_feedback.append("Keep chest up!")
                    form_violations.append("forward_lean")
                    is_correct_form = False
            
            # Enhanced rep counting with hysteresis
            extension_threshold = self.adaptive_thresholds['full_extension_angle']
            
            if avg_knee_angle > extension_threshold and self.rep_stage == "down":
                self.rep_stage = "up"
                
            elif avg_knee_angle < depth_threshold and self.rep_stage == "up":
                self.rep_stage = "down"
                self.rep_count += 1
                
                if is_correct_form:
                    self.correct_reps += 1
                    form_feedback.append("Perfect squat!")
                else:
                    self.incorrect_reps += 1
                    form_feedback.append(f"Incorrect form: {', '.join(form_violations)}")
            
            # Position tracking for consistency
            self.position_history.append({
                'knee_angle': avg_knee_angle,
                'form_violations': form_violations,
                'timestamp': datetime.now()
            })
            
            # Generate comprehensive feedback
            if not form_feedback:
                if self.rep_stage == "down":
                    form_feedback.append("Good depth maintained!")
                else:
                    form_feedback.append("Ready for squat")
            
            # Add rep count info
            if self.rep_count > 0:
                accuracy = (self.correct_reps / self.rep_count) * 100
                form_feedback.append(f"Accuracy: {accuracy:.1f}%")
            
            feedback_text = " | ".join(form_feedback)
            color = Config.FEEDBACK_COLORS['good'] if is_correct_form else Config.FEEDBACK_COLORS['error']
            
            return feedback_text, color
            
        except Exception as e:
            self.logger.error(f"Squat analysis error: {e}")
            return f"Analysis error: {str(e)}", Config.FEEDBACK_COLORS['warning']
    
    def analyze_advanced_pushups(self, landmarks, image_shape):
        """Advanced push-up analysis with comprehensive form checking"""
        try:
            # Get key landmarks
            left_shoulder = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_SHOULDER, image_shape)
            left_elbow = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_ELBOW, image_shape)
            left_wrist = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_WRIST, image_shape)
            left_hip = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_HIP, image_shape)
            left_knee = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_KNEE, image_shape)
            left_ankle = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_ANKLE, image_shape)
            
            if not all([left_shoulder, left_elbow, left_wrist, left_hip]):
                return "Cannot detect upper body", Config.FEEDBACK_COLORS['warning']
            
            # Calculate elbow angle
            elbow_angle = self.calculate_angle_with_smoothing(left_shoulder, left_elbow, left_wrist)
            
            if elbow_angle is None:
                return "Calculating angles...", Config.FEEDBACK_COLORS['warning']
            
            # Calculate body alignment
            body_points = [left_shoulder, left_hip]
            if left_knee and left_ankle:
                body_points.extend([left_knee, left_ankle])
            
            # Check body straightness
            body_alignment_score = self._calculate_body_straightness(body_points)
            
            form_feedback = []
            form_violations = []
            is_correct_form = True
            
            # Check body alignment
            if body_alignment_score > self.adaptive_thresholds['body_alignment_tolerance']:
                form_feedback.append("Keep body straight!")
                form_violations.append("body_sag")
                is_correct_form = False
            
            # Check push-up depth
            depth_threshold = self.adaptive_thresholds['good_depth_angle']
            if elbow_angle > depth_threshold and self.rep_stage == "down":
                form_feedback.append("Go lower!")
                form_violations.append("insufficient_depth")
                is_correct_form = False
            
            # Check hand position (simplified - based on elbow angle)
            if elbow_angle < 45 and self.rep_stage == "down":
                form_feedback.append("Hands too close!")
                form_violations.append("narrow_grip")
                is_correct_form = False
            
            # Enhanced rep counting
            extension_threshold = self.adaptive_thresholds['full_extension_angle']
            
            if elbow_angle > extension_threshold and self.rep_stage == "down":
                self.rep_stage = "up"
                
            elif elbow_angle < depth_threshold and self.rep_stage == "up":
                self.rep_stage = "down"
                self.rep_count += 1
                
                if is_correct_form:
                    self.correct_reps += 1
                    form_feedback.append("Excellent push-up!")
                else:
                    self.incorrect_reps += 1
                    form_feedback.append(f"Form issues: {', '.join(form_violations)}")
            
            # Generate feedback
            if not form_feedback:
                if body_alignment_score <= self.adaptive_thresholds['body_alignment_tolerance']:
                    form_feedback.append("Perfect form!")
                else:
                    form_feedback.append("Maintain position")
            
            # Add performance metrics
            if self.rep_count > 0:
                accuracy = (self.correct_reps / self.rep_count) * 100
                form_feedback.append(f"Accuracy: {accuracy:.1f}%")
            
            feedback_text = " | ".join(form_feedback)
            color = Config.FEEDBACK_COLORS['good'] if is_correct_form else Config.FEEDBACK_COLORS['error']
            
            return feedback_text, color
            
        except Exception as e:
            self.logger.error(f"Push-up analysis error: {e}")
            return f"Analysis error: {str(e)}", Config.FEEDBACK_COLORS['warning']
    
    def _calculate_body_straightness(self, body_points):
        """Calculate how straight the body is (lower score = straighter)"""
        if len(body_points) < 2:
            return 100  # Return high score if insufficient points
        
        # Calculate deviations from a straight line
        deviations = []
        
        for i in range(1, len(body_points) - 1):
            # Calculate angle at each intermediate point
            angle = MathUtils.calculate_angle_3d(
                body_points[i-1], 
                body_points[i], 
                body_points[i+1]
            )
            
            # Deviation from straight line (180 degrees)
            deviation = abs(180 - angle)
            deviations.append(deviation)
        
        return np.mean(deviations) if deviations else 0
    
    def analyze_advanced_planks(self, landmarks, image_shape):
        """Advanced plank analysis with hold timer and stability check"""
        try:
            # Get key landmarks
            left_shoulder = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_SHOULDER, image_shape)
            left_hip = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_HIP, image_shape)
            left_knee = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_KNEE, image_shape)
            left_ankle = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_ANKLE, image_shape)
            
            if not all([left_shoulder, left_hip, left_knee]):
                return "Cannot detect pose", Config.FEEDBACK_COLORS['warning']
            
            # Calculate body alignment
            body_points = [left_shoulder, left_hip, left_knee]
            if left_ankle:
                body_points.append(left_ankle)
            
            alignment_score = self._calculate_body_straightness(body_points)
            
            form_feedback = []
            is_good_form = alignment_score <= self.adaptive_thresholds.get('stability_tolerance', 10)
            
            # Check plank form
            if is_good_form:
                self.hold_timer += 1  # Increment hold timer
                form_feedback.append(f"Perfect plank! Hold: {self.hold_timer//30}s")
                
                # Award "reps" for sustained holds
                if self.hold_timer > 0 and self.hold_timer % (30 * 10) == 0:  # Every 10 seconds
                    self.correct_reps += 1
                    form_feedback.append("10-second hold completed!")
                    
            else:
                self.hold_timer = max(0, self.hold_timer - 2)  # Decay timer for bad form
                
                if alignment_score > 20:
                    form_feedback.append("Hips too high!")
                elif alignment_score < -20:
                    form_feedback.append("Hips sagging!")
                else:
                    form_feedback.append("Keep body straight!")
                
                self.incorrect_reps += 1 if self.hold_timer == 0 else 0
            
            # Calculate stability (consistency over time)
            self.position_history.append({
                'alignment_score': alignment_score,
                'timestamp': datetime.now()
            })
            
            if len(self.position_history) >= 10:
                stability = np.std([p['alignment_score'] for p in list(self.position_history)[-10:]])
                if stability > 5:
                    form_feedback.append("Stay steady!")
            
            feedback_text = " | ".join(form_feedback)
            color = Config.FEEDBACK_COLORS['good'] if is_good_form else Config.FEEDBACK_COLORS['error']
            
            return feedback_text, color
            
        except Exception as e:
            self.logger.error(f"Plank analysis error: {e}")
            return f"Analysis error: {str(e)}", Config.FEEDBACK_COLORS['warning']
    
    def analyze_frame(self, frame):
        """Main analysis function with enhanced processing"""
        try:
            # Convert to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            
            # Process with MediaPipe
            results = self.pose.process(rgb_frame)
            
            if results.pose_landmarks:
                # Draw enhanced pose landmarks
                self._draw_enhanced_landmarks(frame, results.pose_landmarks)
                
                # Perform exercise-specific analysis
                if self.exercise_type == "squats":
                    self.feedback_message, self.feedback_color = self.analyze_advanced_squats(
                        results.pose_landmarks, frame.shape)
                elif self.exercise_type == "pushups":
                    self.feedback_message, self.feedback_color = self.analyze_advanced_pushups(
                        results.pose_landmarks, frame.shape)
                elif self.exercise_type == "lunges":
                    self.feedback_message, self.feedback_color = self.analyze_advanced_lunges(
                        results.pose_landmarks, frame.shape)
                elif self.exercise_type == "planks":
                    self.feedback_message, self.feedback_color = self.analyze_advanced_planks(
                        results.pose_landmarks, frame.shape)
                
            else:
                self.feedback_message = "Move into camera view"
                self.feedback_color = Config.FEEDBACK_COLORS['warning']
                self.hold_timer = max(0, self.hold_timer - 1)  # Decay plank timer
            
            return frame
            
        except Exception as e:
            self.logger.error(f"Frame analysis error: {e}")
            self.feedback_message = f"Processing error: {str(e)}"
            self.feedback_color = Config.FEEDBACK_COLORS['error']
            return frame
    
    # def _draw_enhanced_landmarks(self, frame, landmarks):
    #     """Draw enhanced pose landmarks with custom styling"""
    #     # Draw standard pose landmarks
    #     self.mp_drawing.draw_landmarks(
    #         frame, 
    #         landmarks, 
    #         self.mp_pose.POSE_CONNECTIONS,
    #         landmark_drawing_spec=mp.solutions.drawing_styles.get_default_pose_landmarks_style(),
    #         connection_drawing_spec=mp.solutions.drawing_styles.get_default_pose_connections_style()
    #     )
        
    #     # Add custom annotations for key joints based on exercise
    #     if self.exercise_type in ["squats", "lunges"]:
    #         # Highlight knee joints
    #         self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.LEFT_KNEE)
    #         self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.RIGHT_KNEE)
            
    #     elif self.exercise_type == "pushups":
    #         # Highlight elbow joints
    #         self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.LEFT_ELBOW)
    #         self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.RIGHT_ELBOW)
    # def _draw_enhanced_landmarks(self, frame, landmarks):
    #         """Draw enhanced pose landmarks with custom styling"""
    #     # Draw standard pose landmarks
    #         self.mp_drawing.draw_landmarks(
    #          frame, 
    #          landmarks, 
    #          self.mp_pose.POSE_CONNECTIONS,
    #          landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
    #          # Removed connection_drawing_spec (not available in new versions)
    #      )
    
    #      # Add custom annotations for key joints based on exercise
    #         if self.exercise_type in ["squats", "lunges"]:
    #          # Highlight knee joints
    #          self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.LEFT_KNEE)
    #          self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.RIGHT_KNEE)
    
    #         elif self.exercise_type == "pushups":
    #          # Highlight elbow joints
    #          self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.LEFT_ELBOW)
    #          self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.RIGHT_ELBOW)
# In the _draw_enhanced_landmarks method, replace with:
    # def _draw_enhanced_landmarks(self, frame, landmarks):
    #     """Draw enhanced pose landmarks with custom styling"""
    #     # Draw standard pose landmarks
    #     self.mp_drawing.draw_landmarks(
    #         frame, 
    #         landmarks, 
    #         self.mp_pose.POSE_CONNECTIONS,
    #         landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
    #     )

    #     # Add custom annotations for key joints based on exercise
    #     if self.exercise_type in ["squats", "lunges"]:
    #         # Highlight knee joints
    #         self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.LEFT_KNEE)
    #         self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.RIGHT_KNEE)

    #     elif self.exercise_type == "pushups":
    #         # Highlight elbow joints
    #         self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.LEFT_ELBOW)
    #         self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.RIGHT_ELBOW)
    def _draw_enhanced_landmarks(self, frame, landmarks):
        """Draw enhanced pose landmarks with custom styling"""
        try:
            # Draw standard pose landmarks
            self.mp_drawing.draw_landmarks(
                frame, 
                landmarks, 
                self.mp_pose.POSE_CONNECTIONS,
                landmark_drawing_spec=self.mp_drawing_styles.get_default_pose_landmarks_style()
            )
            
            # Add custom annotations for key joints based on exercise
            if self.exercise_type in ["squats", "lunges"]:
                # Highlight knee joints
                self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.LEFT_KNEE)
                self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.RIGHT_KNEE)
                
            elif self.exercise_type == "pushups":
                # Highlight elbow joints
                self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.LEFT_ELBOW)
                self._highlight_joint(frame, landmarks, self.mp_pose.PoseLandmark.RIGHT_ELBOW)
                
        except Exception as e:
            self.logger.error(f"Error drawing enhanced landmarks: {e}")
                
    def _highlight_joint(self, frame, landmarks, joint_landmark):
            """Highlight specific joint with colored circle"""
            try:
                if landmarks.landmark:
                    landmark = landmarks.landmark[joint_landmark]
                if landmark.visibility > 0.5:
                    x = int(landmark.x * frame.shape[1])
                    y = int(landmark.y * frame.shape[0])
                    cv2.circle(frame, (x, y), 8, (0, 255, 255), -1)  # Yellow circle
            except:
                pass
            
    def analyze_advanced_lunges(self, landmarks, image_shape):
        """Advanced lunge analysis (placeholder for implementation)"""
        # Similar implementation pattern as squats but adapted for lunges
        return "Lunge analysis in progress...", Config.FEEDBACK_COLORS['neutral']
    
    def get_session_summary(self):
        """Get comprehensive session summary"""
        duration = (datetime.now() - self.session_start_time).total_seconds() if self.session_start_time else 0
        accuracy = (self.correct_reps / self.rep_count * 100) if self.rep_count > 0 else 0
        
        return {
            'exercise_type': self.exercise_type,
            'duration_minutes': duration / 60,
            'total_reps': self.rep_count,
            'correct_reps': self.correct_reps,
            'incorrect_reps': self.incorrect_reps,
            'accuracy_percentage': accuracy,
            'form_violations': list(set([v for pos in self.position_history for v in pos.get('form_violations', [])])),
            'user_calibrated': self.user_calibrated,
            'hold_time_seconds': self.hold_timer // 30 if self.exercise_type == "planks" else None
        }
    def analyze_advanced_lunges(self, landmarks, image_shape):
        """Advanced lunge analysis with comprehensive form checking"""
        try:
            # Get key landmarks
            left_hip = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_HIP, image_shape)
            left_knee = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_KNEE, image_shape)
            left_ankle = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.LEFT_ANKLE, image_shape)
            right_hip = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.RIGHT_HIP, image_shape)
            right_knee = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.RIGHT_KNEE, image_shape)
            right_ankle = self.get_landmark_coords(landmarks, self.mp_pose.PoseLandmark.RIGHT_ANKLE, image_shape)
            
            if not all([left_hip, left_knee, left_ankle, right_hip, right_knee, right_ankle]):
                return "Cannot detect full pose", Config.FEEDBACK_COLORS['warning']
            
            # Calculate angles
            left_knee_angle = self.calculate_angle_with_smoothing(left_hip, left_knee, left_ankle)
            right_knee_angle = self.calculate_angle_with_smoothing(right_hip, right_knee, right_ankle)
            
            if not all([left_knee_angle, right_knee_angle]):
                return "Calculating angles...", Config.FEEDBACK_COLORS['warning']
            
            # Determine which leg is forward (lunge leg)
            left_ankle_x = left_ankle[0]
            right_ankle_x = right_ankle[0]
            
            if left_ankle_x > right_ankle_x:  # Left leg is forward
                lunge_angle = left_knee_angle
                support_angle = right_knee_angle
                lunge_knee = left_knee
                support_knee = right_knee
            else:  # Right leg is forward
                lunge_angle = right_knee_angle
                support_angle = left_knee_angle
                lunge_knee = right_knee
                support_knee = left_knee
            
            # Advanced form analysis
            form_feedback = []
            form_violations = []
            is_correct_form = True
            
            # Check lunge depth
            depth_threshold = self.adaptive_thresholds['good_depth_angle']
            if lunge_angle > depth_threshold and self.rep_stage == "down":
                form_feedback.append("Go deeper!")
                form_violations.append("insufficient_depth")
                is_correct_form = False
            
            # Check knee alignment (front knee shouldn't go past toes)
            if lunge_knee and left_ankle:  # Simplified check
                knee_toe_distance = abs(lunge_knee[0] - left_ankle[0])
                if knee_toe_distance < 20:  # Knee too far forward
                    form_feedback.append("Keep knee behind toes!")
                    form_violations.append("knee_over_toe")
                    is_correct_form = False
            
            # Check balance (back knee should be almost straight)
            if support_angle < 160 and self.rep_stage == "down":
                form_feedback.append("Straighten back leg!")
                form_violations.append("bent_back_leg")
                is_correct_form = False
            
            # Enhanced rep counting with hysteresis
            extension_threshold = self.adaptive_thresholds['full_extension_angle']
            
            if lunge_angle > extension_threshold and self.rep_stage == "down":
                self.rep_stage = "up"
                
            elif lunge_angle < depth_threshold and self.rep_stage == "up":
                self.rep_stage = "down"
                self.rep_count += 1
                
                if is_correct_form:
                    self.correct_reps += 1
                    form_feedback.append("Perfect lunge!")
                else:
                    self.incorrect_reps += 1
                    form_feedback.append(f"Incorrect form: {', '.join(form_violations)}")
            
            # Generate comprehensive feedback
            if not form_feedback:
                if self.rep_stage == "down":
                    form_feedback.append("Good depth maintained!")
                else:
                    form_feedback.append("Ready for lunge")
            
            # Add rep count info
            if self.rep_count > 0:
                accuracy = (self.correct_reps / self.rep_count) * 100
                form_feedback.append(f"Accuracy: {accuracy:.1f}%")
            
            feedback_text = " | ".join(form_feedback)
            color = Config.FEEDBACK_COLORS['good'] if is_correct_form else Config.FEEDBACK_COLORS['error']
            
            return feedback_text, color
            
        except Exception as e:
            self.logger.error(f"Lunge analysis error: {e}")
            return f"Analysis error: {str(e)}", Config.FEEDBACK_COLORS['warning']
        
def main():
    # Initialize analyzer
    analyzer = AdvancedExerciseAnalyzer()
    analyzer.set_exercise_type("squats")  # Default exercise (can change to pushups, lunges, planks)

    # Open webcam
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("❌ Error: Cannot open webcam")
        return

    print("✅ Starting Exercise Analyzer. Press 'q' to quit, 's' for squats, 'p' for pushups, 'l' for lunges, 'k' for planks.")

    while True:
        ret, frame = cap.read()
        if not ret:
            print("❌ Failed to grab frame")
            break

        # Analyze frame
        analyzed_frame = analyzer.analyze_frame(frame)

        # Show feedback overlay
        cv2.putText(
            analyzed_frame,
            analyzer.feedback_message,
            (30, 50),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            analyzer.feedback_color,
            2,
            cv2.LINE_AA
        )

        # Show rep counter
        counter_text = f"Reps: {analyzer.rep_count} | Correct: {analyzer.correct_reps} | Incorrect: {analyzer.incorrect_reps}"
        cv2.putText(
            analyzed_frame,
            counter_text,
            (30, 100),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 255, 255),
            2,
            cv2.LINE_AA
        )

        # Display frame
        cv2.imshow("Advanced Exercise Analyzer", analyzed_frame)

        # Key controls
        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):  # Quit
            break
        elif key == ord("s"):  # Switch to squats
            analyzer.set_exercise_type("squats")
        elif key == ord("p"):  # Switch to pushups
            analyzer.set_exercise_type("pushups")
        elif key == ord("l"):  # Switch to lunges
            analyzer.set_exercise_type("lunges")
        elif key == ord("k"):  # Switch to planks
            analyzer.set_exercise_type("planks")

    # Release resources
    cap.release()
    cv2.destroyAllWindows()

    # Print session summary
    summary = analyzer.get_session_summary()
    print("\n📊 Session Summary:")
    for key, value in summary.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
