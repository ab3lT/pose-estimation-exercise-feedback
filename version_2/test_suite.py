# test_suite.py - Comprehensive testing module
"""
Comprehensive test suite for AI Fitness Trainer
Tests pose estimation, exercise analysis, and GUI components
"""

import unittest
import numpy as np
import cv2
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pose_estimation_app import PoseEstimator, ExerciseAnalyzer, DatabaseManager
from advanced_exercise_analyzer import AdvancedExerciseAnalyzer
from config import Config

class TestPoseEstimator(unittest.TestCase):
    """Test pose estimation functionality"""
    
    def setUp(self):
        self.pose_estimator = PoseEstimator()
    
    def test_angle_calculation(self):
        """Test angle calculation between three points"""
        # Test right angle (90 degrees)
        point_a = [0, 1]
        point_b = [0, 0]
        point_c = [1, 0]
        
        angle = self.pose_estimator.calculate_angle(point_a, point_b, point_c)
        self.assertAlmostEqual(angle, 90.0, places=1)
    
    def test_straight_line_angle(self):
        """Test angle calculation for straight line (180 degrees)"""
        point_a = [0, 0]
        point_b = [1, 0]
        point_c = [2, 0]
        
        angle = self.pose_estimator.calculate_angle(point_a, point_b, point_c)
        self.assertAlmostEqual(angle, 180.0, places=1)
    
    def test_landmark_extraction(self):
        """Test landmark coordinate extraction"""
        # Mock landmarks
        mock_landmarks = Mock()
        mock_landmark = Mock()
        mock_landmark.x = 0.5
        mock_landmark.y = 0.3
        mock_landmarks.landmark = [mock_landmark]
        
        image_shape = (480, 640, 3)  # height, width, channels
        coords = self.pose_estimator.get_landmark_coords(mock_landmarks, 0, image_shape)
        
        expected_x = 0.5 * 640  # 320
        expected_y = 0.3 * 480  # 144
        
        self.assertEqual(coords, [expected_x, expected_y])

class TestExerciseAnalyzer(unittest.TestCase):
    """Test exercise analysis functionality"""
    
    def setUp(self):
        self.analyzer = ExerciseAnalyzer()
    
    def test_exercise_type_setting(self):
        """Test setting different exercise types"""
        exercises = ["squats", "pushups", "lunges", "planks"]
        
        for exercise in exercises:
            self.analyzer.set_exercise_type(exercise)
            self.assertEqual(self.analyzer.exercise_type, exercise)
            self.assertEqual(self.analyzer.rep_count, 0)
    
    def test_counter_reset(self):
        """Test counter reset functionality"""
        # Set some values
        self.analyzer.rep_count = 10
        self.analyzer.correct_reps = 8
        self.analyzer.incorrect_reps = 2
        
        # Reset
        self.analyzer.reset_counters()
        
        # Check reset
        self.assertEqual(self.analyzer.rep_count, 0)
        self.assertEqual(self.analyzer.correct_reps, 0)
        self.assertEqual(self.analyzer.incorrect_reps, 0)
    
    @patch('cv2.VideoCapture')
    def test_frame_analysis_no_pose(self, mock_cap):
        """Test frame analysis when no pose is detected"""
        # Create mock frame
        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        
        # Mock MediaPipe to return no landmarks
        with patch.object(self.analyzer.pose_estimator.pose, 'process') as mock_process:
            mock_result = Mock()
            mock_result.pose_landmarks = None
            mock_process.return_value = mock_result
            
            result_frame = self.analyzer.analyze_frame(frame)
            
            self.assertEqual(self.analyzer.feedback_message, "No pose detected")
            self.assertIsInstance(result_frame, np.ndarray)

class TestAdvancedExerciseAnalyzer(unittest.TestCase):
    """Test advanced exercise analysis functionality"""
    
    def setUp(self):
        self.analyzer = AdvancedExerciseAnalyzer()
    
    def test_angle_smoothing(self):
        """Test angle smoothing functionality"""
        # Add some angles to history
        angles = [85, 87, 89, 91, 88, 86, 90]
        for angle in angles:
            self.analyzer.angle_history.append(angle)
        
        # Test smoothing
        from utils import MathUtils
        smoothed = MathUtils.smooth_angle(list(self.analyzer.angle_history))
        
        # Should be close to the average
        expected = np.mean(angles[-5:])  # Last 5 values
        self.assertAlmostEqual(smoothed, expected, places=1)
    
    def test_user_calibration(self):
        """Test user calibration functionality"""
        # Create mock landmark sequences
        mock_landmarks_list = []
        for _ in range(35):  # More than CALIBRATION_SAMPLES
            mock_landmarks = self._create_mock_landmarks()
            mock_landmarks_list.append(mock_landmarks)
        
        # Test calibration
        result = self.analyzer.calibrate_user(mock_landmarks_list)
        
        self.assertTrue(result)
        self.assertTrue(self.analyzer.user_calibrated)
        self.assertIsInstance(self.analyzer.user_proportions, dict)
    
    def _create_mock_landmarks(self):
        """Create mock MediaPipe landmarks"""
        mock_landmarks = Mock()
        mock_landmarks.landmark = []
        
        # Create 33 landmarks (MediaPipe standard)
        for i in range(33):
            landmark = Mock()
            landmark.x = np.random.uniform(0.2, 0.8)
            landmark.y = np.random.uniform(0.1, 0.9)
            landmark.z = np.random.uniform(-0.5, 0.5)
            landmark.visibility = np.random.uniform(0.6, 1.0)
            mock_landmarks.landmark.append(landmark)
        
        return mock_landmarks
    
    def test_session_summary(self):
        """Test session summary generation"""
        # Set some session data
        self.analyzer.rep_count = 20
        self.analyzer.correct_reps = 15
        self.analyzer.incorrect_reps = 5
        self.analyzer.exercise_type = "squats"
        
        summary = self.analyzer.get_session_summary()
        
        self.assertEqual(summary['total_reps'], 20)
        self.assertEqual(summary['correct_reps'], 15)
        self.assertEqual(summary['accuracy_percentage'], 75.0)
        self.assertEqual(summary['exercise_type'], "squats")

class TestDatabaseManager(unittest.TestCase):
    """Test database functionality"""
    
    def setUp(self):
        # Use in-memory database for testing
        self.db_manager = DatabaseManager(":memory:")
    
    def test_database_initialization(self):
        """Test database table creation"""
        # Database should be initialized without errors
        self.assertIsNotNone(self.db_manager.db_path)
    
    def test_workout_saving(self):
        """Test saving workout data"""
        # Save a workout
        self.db_manager.save_workout("squats", 15, 12, 3, 5.5)
        
        # Retrieve workout history
        history = self.db_manager.get_workout_history(30)
        
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0][2], "squats")  # exercise_type column
        self.assertEqual(history[0][3], 15)  # total_reps column
    
    def test_workout_history_retrieval(self):
        """Test retrieving workout history"""
        # Save multiple workouts
        workouts = [
            ("squats", 20, 18, 2, 6.0),
            ("pushups", 15, 10, 5, 4.5),
            ("lunges", 12, 12, 0, 3.0)
        ]
        
        for workout in workouts:
            self.db_manager.save_workout(*workout)
        
        # Get history
        history = self.db_manager.get_workout_history(30)
        
        self.assertEqual(len(history), 3)

class TestConfiguration(unittest.TestCase):
    """Test configuration settings"""
    
    def test_config_values(self):
        """Test that configuration values are properly set"""
        self.assertIsInstance(Config.VIDEO_WIDTH, int)
        self.assertIsInstance(Config.VIDEO_HEIGHT, int)
        self.assertIsInstance(Config.SQUAT_THRESHOLDS, dict)
        self.assertIn('good_depth_angle', Config.SQUAT_THRESHOLDS)
    
    def test_feedback_colors(self):
        """Test feedback color configuration"""
        self.assertIn('good', Config.FEEDBACK_COLORS)
        self.assertIn('error', Config.FEEDBACK_COLORS)
        self.assertIsInstance(Config.FEEDBACK_COLORS['good'], tuple)

class TestUtils(unittest.TestCase):
    """Test utility functions"""
    
    def test_distance_calculation(self):
        """Test distance calculation utility"""
        from utils import MathUtils
        
        point1 = [0, 0]
        point2 = [3, 4]
        
        distance = MathUtils.calculate_distance(point1, point2)
        self.assertEqual(distance, 5.0)  # 3-4-5 triangle
    
    def test_file_operations(self):
        """Test file utility operations"""
        from utils import FileUtils
        
        # Test JSON save/load
        test_data = {"test": "value", "number": 42}
        test_file = "test_temp.json"
        
        # Save
        success = FileUtils.save_json(test_data, test_file)
        self.assertTrue(success)
        
        # Load
        loaded_data = FileUtils.load_json(test_file)
        self.assertEqual(loaded_data, test_data)
        
        # Cleanup
        if os.path.exists(test_file):
            os.remove(test_file)

class TestPerformance(unittest.TestCase):
    """Test performance-related functionality"""
    
    def test_frame_processing_speed(self):
        """Test that frame processing is reasonably fast"""
        analyzer = ExerciseAnalyzer()
        
        # Create test frame
        frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        import time
        start_time = time.time()
        
        # Process multiple frames
        for _ in range(10):
            analyzer.analyze_frame(frame)
        
        end_time = time.time()
        avg_time_per_frame = (end_time - start_time) / 10
        
        # Should process faster than 100ms per frame for real-time performance
        self.assertLess(avg_time_per_frame, 0.1, "Frame processing too slow for real-time")

def run_all_tests():
    """Run all tests and generate report"""
    print("🧪 Running AI Fitness Trainer Test Suite")
    print("=" * 50)
    
    # Create test suite
    test_classes = [
        TestPoseEstimator,
        TestExerciseAnalyzer,
        TestAdvancedExerciseAnalyzer,
        TestDatabaseManager,
        TestConfiguration,
        TestUtils,
        TestPerformance
    ]
    
    total_tests = 0
    total_failures = 0
    total_errors = 0
    
    for test_class in test_classes:
        print(f"\n🔍 Testing {test_class.__name__}")
        
        suite = unittest.TestLoader().loadTestsFromTestCase(test_class)
        runner = unittest.TextTestRunner(verbosity=2, stream=open(os.devnull, 'w'))
        result = runner.run(suite)
        
        total_tests += result.testsRun
        total_failures += len(result.failures)
        total_errors += len(result.errors)
        
        if result.failures:
            print(f"  ❌ {len(result.failures)} failures")
            for test, traceback in result.failures:
                print(f"    - {test}: {traceback.split('AssertionError:')[-1].strip()}")
        
        if result.errors:
            print(f"  ⚠️  {len(result.errors)} errors")
            for test, traceback in result.errors:
                print(f"    - {test}: Error occurred")
        
        if not result.failures and not result.errors:
            print(f"  ✅ All {result.testsRun} tests passed")
    
    # Final report
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    print(f"Total tests run: {total_tests}")
    print(f"Failures: {total_failures}")
    print(f"Errors: {total_errors}")
    
    if total_failures == 0 and total_errors == 0:
        print("🎉 All tests passed!")
        return True
    else:
        print("❌ Some tests failed. Please review and fix issues.")
        return False

# main execution
if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="AI Fitness Trainer Deployment & Testing")
    parser.add_argument("--deploy", action="store_true", help="Deploy the application")
    parser.add_argument("--test", action="store_true", help="Run test suite")
    parser.add_argument("--installer", action="store_true", help="Create installer package")
    parser.add_argument("--all", action="store_true", help="Run tests and deploy")
    
    args = parser.parse_args()
    
    if args.test or args.all:
        print("Starting test suite...")
        test_success = run_all_tests()
        if not test_success and not args.all:
            sys.exit(1)
    
    if args.deploy or args.all:
        print("\nStarting deployment...")
        deployer = AppDeployer()
        deploy_success = deployer.deploy(create_installer=args.installer)
        if not deploy_success:
            sys.exit(1)
    
    if not any([args.deploy, args.test, args.all]):
        parser.print_help()
