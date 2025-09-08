# Save as pose_exercise_feedback.py
import cv2
import mediapipe as mp
import numpy as np
from collections import deque
import time
import math

mp_pose = mp.solutions.pose
mp_drawing = mp.solutions.drawing_utils

# --- Geometry helpers ---
def angle_between(a, b, c):
    """Return angle ABC in degrees (B is vertex). Points are (x,y)."""
    a = np.array(a); b = np.array(b); c = np.array(c)
    ba = a - b
    bc = c - b
    cos_angle = np.dot(ba, bc) / (np.linalg.norm(ba) * np.linalg.norm(bc) + 1e-8)
    cos_angle = np.clip(cos_angle, -1.0, 1.0)
    return math.degrees(math.acos(cos_angle))

def midpoint(p, q):
    return ((p[0]+q[0])/2, (p[1]+q[1])/2)

# Small EMA smoother for 2D points
class SmoothBuffer:
    def __init__(self, alpha=0.6):
        self.alpha = alpha
        self.prev = None
    def update(self, pt):
        if pt is None:
            return None
        if self.prev is None:
            self.prev = pt
        else:
            self.prev = (self.alpha * np.array(pt) + (1-self.alpha) * np.array(self.prev)).tolist()
        return tuple(self.prev)

# --- Exercise detectors/state machines ---
class RepetitionCounter:
    def __init__(self, up_thresh, down_thresh):
        self.state = "up"  # or "down"
        self.count = 0
        self.up_thresh = up_thresh
        self.down_thresh = down_thresh

    def update(self, value):
        # value: angle or normalized metric where lower means squat down, higher means stand
        if self.state == "up" and value < self.down_thresh:
            self.state = "down"
        elif self.state == "down" and value > self.up_thresh:
            self.state = "up"
            self.count += 1
        return self.count

# --- Setup ---
cap = cv2.VideoCapture(0)
pose = mp_pose.Pose(min_detection_confidence=0.5, min_tracking_confidence=0.5)

# smoothing buffers
smoothers = {i: SmoothBuffer(alpha=0.6) for i in range(33)}

# State machines: thresholds are example starting points
# For squats: use hip-knee-ankle angle (knee angle). Standing ~ 170-180 deg, squat ~ 80-100 deg.
squat_counter = RepetitionCounter(up_thresh=160, down_thresh=110)

# For push-ups: use elbow angle. Up ~ 160-180 deg, down ~ 60-90 deg
pushup_counter = RepetitionCounter(up_thresh=150, down_thresh=90)

prev_time = time.time()
fps = 0

while True:
    ret, frame = cap.read()
    if not ret:
        break
    h, w = frame.shape[:2]
    img_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = pose.process(img_rgb)

    landmarks = {}
    if results.pose_landmarks:
        for idx, lm in enumerate(results.pose_landmarks.landmark):
            x, y = int(lm.x * w), int(lm.y * h)
            landmarks[idx] = (x, y, lm.visibility)

        # Smooth (x,y)
        for i in list(landmarks.keys()):
            pt = (landmarks[i][0], landmarks[i][1])
            s = smoothers[i].update(pt)
            landmarks[i] = (int(s[0]), int(s[1]), landmarks[i][2])

        # --- Compute squat metrics (use right side, but average both sides if you like) ---
        R_hip = landmarks[24][:2] if 24 in landmarks else None
        R_knee = landmarks[26][:2] if 26 in landmarks else None
        R_ankle = landmarks[28][:2] if 28 in landmarks else None
        L_hip = landmarks[23][:2] if 23 in landmarks else None
        L_knee = landmarks[25][:2] if 25 in landmarks else None
        L_ankle = landmarks[27][:2] if 27 in landmarks else None

        # knee angle = hip-knee-ankle
        knee_angle_r = angle_between(R_hip, R_knee, R_ankle) if None not in (R_hip, R_knee, R_ankle) else None
        knee_angle_l = angle_between(L_hip, L_knee, L_ankle) if None not in (L_hip, L_knee, L_ankle) else None
        knee_angle = None
        if knee_angle_r and knee_angle_l:
            knee_angle = (knee_angle_r + knee_angle_l) / 2
        elif knee_angle_r:
            knee_angle = knee_angle_r
        elif knee_angle_l:
            knee_angle = knee_angle_l

        # torso angle (shoulder-hip vertical alignment)
        R_shoulder = landmarks[12][:2] if 12 in landmarks else None
        L_shoulder = landmarks[11][:2] if 11 in landmarks else None
        shoulders = midpoint(R_shoulder, L_shoulder) if R_shoulder and L_shoulder else None
        hips = midpoint(R_hip, L_hip) if R_hip and L_hip else None
        torso_angle = None
        if shoulders and hips:
            dx = shoulders[0] - hips[0]
            dy = shoulders[1] - hips[1]
            torso_angle = abs(math.degrees(math.atan2(dy, dx)))  # angle relative to horizontal
            # for vertical alignment consider 90 - torso_angle etc.

        # update squat rep counter using knee_angle (higher == standing)
        if knee_angle:
            squat_count = squat_counter.update(knee_angle)

        # --- Push-up metrics: elbow angle and body alignment ---
        R_elbow = landmarks[14][:2] if 14 in landmarks else None
        R_wrist = landmarks[16][:2] if 16 in landmarks else None
        R_shoulder = landmarks[12][:2] if 12 in landmarks else None
        L_elbow = landmarks[13][:2] if 13 in landmarks else None
        L_wrist = landmarks[15][:2] if 15 in landmarks else None
        L_shoulder = landmarks[11][:2] if 11 in landmarks else None

        elbow_angle_r = angle_between(R_shoulder, R_elbow, R_wrist) if None not in (R_shoulder, R_elbow, R_wrist) else None
        elbow_angle_l = angle_between(L_shoulder, L_elbow, L_wrist) if None not in (L_shoulder, L_elbow, L_wrist) else None
        elbow_angle = None
        if elbow_angle_r and elbow_angle_l:
            elbow_angle = (elbow_angle_r + elbow_angle_l)/2
        elif elbow_angle_r:
            elbow_angle = elbow_angle_r
        elif elbow_angle_l:
            elbow_angle = elbow_angle_l

        # body straightness: angle between shoulders and hips relative to horizontal
        body_straight = None
        if shoulders and hips:
            dx = shoulders[0] - hips[0]
            dy = shoulders[1] - hips[1]
            body_straight = abs(math.degrees(math.atan2(dy, dx)))

        if elbow_angle:
            pushup_count = pushup_counter.update(elbow_angle)

        # --- Form checks / heuristics ---
        feedback = []
        # Squat checks
        if knee_angle:
            if knee_angle > 165:
                pass  # standing
            elif knee_angle < 95:
                # deep squat; check heels up or knee-over-toe using projection
                # knee x vs ankle x: if knee significantly forward of ankle -> knee over toes
                if R_knee and R_ankle and (R_knee[0] < R_ankle[0] - 20 or R_knee[0] > R_ankle[0] + 20):
                    feedback.append("Knees ahead of ankles — avoid excessive knee travel")
            elif 95 <= knee_angle <= 140:
                pass  # good depth (subjective)

            # torso too forward? torso_angle large relative to vertical
            if torso_angle and torso_angle > 35:  # 35 degrees horizontal-ish = leaning
                feedback.append("Torso leaning too far forward — keep chest up")

        # Push-up checks
        if elbow_angle:
            if elbow_angle < 80:
                feedback.append("Low depth — try to go lower")
            elif elbow_angle > 160:
                pass  # fully extended
        if body_straight and body_straight < 10:
            feedback.append("Body not straight — hips sagging or raised")

        # Visualization
        annotated = frame.copy()
        mp_drawing.draw_landmarks(annotated, results.pose_landmarks, mp_pose.POSE_CONNECTIONS)

        # Overlay text
        y0 = 30
        def put(text, dy=0, color=(0,255,0)):
            nonlocal annotated, y0
            cv2.putText(annotated, text, (10, y0 + dy), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)

        put(f"FPS: {fps:.1f}")
        if 'squat_count' in locals():
            put(f"Squats: {squat_counter.count}", 30)
        if 'pushup_count' in locals():
            put(f"Push-ups: {pushup_counter.count}", 60)
        if knee_angle:
            put(f"Knee angle: {int(knee_angle)}", 90)
        if elbow_angle:
            put(f"Elbow angle: {int(elbow_angle)}", 120)
        if torso_angle:
            put(f"Torso angle (deg): {int(torso_angle)}", 150)

        # Show feedback in red if problems
        if feedback:
            for i, msg in enumerate(feedback):
                cv2.putText(annotated, "⚠ "+msg, (10, h - 20 - 25*i), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,255), 2)

        cv2.imshow("Exercise Feedback", annotated)

    # FPS calc
    now = time.time()
    fps = 0.9*fps + 0.1*(1.0/(now - prev_time + 1e-6)) if prev_time else 0
    prev_time = now

    key = cv2.waitKey(1)
    if key & 0xFF == ord('q'):
        break

pose.close()
cap.release()
cv2.destroyAllWindows()
