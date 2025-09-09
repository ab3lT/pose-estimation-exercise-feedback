
# standalone_launcher.py - Simple launcher for testing
"""
Standalone launcher for AI Fitness Trainer
Use this for quick testing without full deployment
"""

def launch_app():
    """Launch the application with proper error handling"""
    try:
        # Import and run the main application
        from pose_estimation_app import main
        main()
        
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: python install_dependencies.py")
        
    except Exception as e:
        print(f"❌ Application error: {e}")
        print("Check logs for detailed error information")

if __name__ == "__main__":
    launch_app()