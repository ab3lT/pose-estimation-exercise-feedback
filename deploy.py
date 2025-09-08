# deploy.py - Complete deployment script for all platforms
"""
Complete deployment script for AI Fitness Trainer
Handles building executables for Windows, macOS, and Linux
"""

import os
import sys
import subprocess
import shutil
import platform
from pathlib import Path
import argparse

class AppDeployer:
    """Handle application deployment for multiple platforms"""
    
    def __init__(self):
        self.app_name = "AI_Fitness_Trainer"
        self.version = "1.0.0"
        self.main_script = "test_camera.py"
        self.icon_file = "app_icon.ico"
        self.current_os = platform.system().lower()
        
    # def check_dependencies(self):
    #     """Check if all required tools are installed"""
    #     required_tools = ['pip', 'python']
        
    #     if self.current_os == 'windows':
    #         required_tools.extend(['pyinstaller', 'makensis'])
    #     elif self.current_os == 'darwin':  # macOS
    #         required_tools.extend(['pyinstaller', 'hdiutil'])
    #     else:  # Linux
    #         required_tools.extend(['pyinstaller', 'dpkg-deb'])
        
    #     missing_tools = []
    #     for tool in required_tools:
    #         if not shutil.which(tool):
    #             missing_tools.append(tool)
        
    #     if missing_tools:
    #         print(f"❌ Missing required tools: {', '.join(missing_tools)}")
    #         return False
        
    #     print("✅ All required tools found")
    #     return True
    def check_dependencies(self, skip_installer=False):
        """Check if all required tools are installed"""
        required_tools = ['pip', 'python']

        if self.current_os == 'windows':
            required_tools.append('pyinstaller')
            if not skip_installer:
                required_tools.append('makensis')
        elif self.current_os == 'darwin':  # macOS
            required_tools.extend(['pyinstaller'])
            if not skip_installer:
                required_tools.append('hdiutil')
        else:  # Linux
            required_tools.extend(['pyinstaller'])
            if not skip_installer:
                required_tools.append('dpkg-deb')

        missing_tools = []
        for tool in required_tools:
            if not shutil.which(tool):
                missing_tools.append(tool)

        if missing_tools:
            print(f"❌ Missing required tools: {', '.join(missing_tools)}")
            return False

        print("✅ All required tools found")
        return True
    def install_dependencies(self):
        """Install all required dependencies"""
        print("📦 Installing dependencies...")
        
        try:
            subprocess.run([
                sys.executable, "-m", "pip", "install", "-r", "requirements.txt"
            ], check=True)
            print("✅ Dependencies installed successfully")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to install dependencies: {e}")
            return False
    
#     def create_spec_file(self):
#         """Create PyInstaller spec file with custom settings"""
#         spec_content = f'''
#         # -*- mode: python ; coding: utf-8 -*-

#         block_cipher = None
        
#         a = Analysis(
#             ['{self.main_script}'],
#             pathex=[],
#             binaries=[],
#             datas=[
#                 ('venv/Lib/site-packages/mediapipe', 'mediapipe'),
#                 ('{self.icon_file}', '.'),
#             ],
#     # hiddenimports=[
#     #     'mediapipe',
#     #     'cv2',
#     #     'numpy',
#     #     'PyQt5',
#     #     'matplotlib',
#     #     'pyttsx3',
#     #     'sqlite3',
#     #     'sklearn.utils._cython_blas',
#     #     'sklearn.neighbors.typedefs',
#     #     'sklearn.neighbors.quad_tree',
#     #     'sklearn.tree._utils',
#     # ],
#     hiddenimports=[
#     'mediapipe',
#     'cv2',
#     'numpy',
#     'PyQt5',
#     'PyQt5.QtWidgets',
#     'PyQt5.QtGui',
#     'PyQt5.QtCore',
#     'matplotlib',
#     'pyttsx3',
#     'sqlite3',
#     'sklearn.utils._cython_blas',
#     'sklearn.neighbors.typedefs',
#     'sklearn.neighbors.quad_tree',
#     'sklearn.tree._utils',
# ],
#     hookspath=[],
#     hooksconfig={{}},
#     runtime_hooks=[],
#     excludes=['tkinter', 'unittest', 'email', 'http', 'urllib'],
#     win_no_prefer_redirects=False,
#     win_private_assemblies=False,
#     cipher=block_cipher,
#     noarchive=False,
# )

# pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# exe = EXE(
#     # pyz,
#     # a.scripts,
#     # a.binaries,
#     # a.zipfiles,
#     # a.datas,
#     # [],
#     # name='{self.app_name}',
#     # debug=False,
#     # bootloader_ignore_signals=False,
#     # strip=False,
#     # upx=True,
#     # upx_exclude=[],
#     # runtime_tmpdir=None,
#     # console=False,
#     # disable_windowed_traceback=False,
#     # argv_emulation=False,
#     # target_arch=None,
#     # codesign_identity=None,
#     # entitlements_file=None,
#     # icon='{self.icon_file}',
#     pyz,
#     a.scripts,
#     a.binaries,
#     a.zipfiles,
#     a.datas,
#     [],
#     name='{self.app_name}',
#     debug=False,
#     bootloader_ignore_signals=False,
#     strip=False,
#     upx=True,
#     upx_exclude=[],
#     runtime_tmpdir=None,
#     console=True,  # Changed to True
#     disable_windowed_traceback=False,
#     argv_emulation=False,
#     target_arch=None,
#     codesign_identity=None,
#     entitlements_file=None,
#     icon='{self.icon_file}',
# )

# # macOS app bundle
# {"app = BUNDLE(exe, name=f'{self.app_name}.app', icon='{self.icon_file}', bundle_identifier='com.poseestimation.aifitnesstrainer')" if self.current_os == 'darwin' else ""}
# '''
        
#         with open(f"{self.app_name}.spec", 'w') as f:
#             f.write(spec_content.strip())
        
#         print(f"✅ Created spec file: {self.app_name}.spec")
    
    
    # def create_spec_file(self):
    #     """Create PyInstaller spec file with custom settings"""
    #     spec_content = f'''
    # # -*- mode: python ; coding: utf-8 -*-

    # block_cipher = None

    # a = Analysis(
    #     ['{self.main_script}'],
    #     pathex=[],
    #     binaries=[
    #         ('venv/Lib/site-packages/cv2/opencv_videoio_ffmpeg*.dll', 'cv2')  # Windows FFmpeg
    #     ],
    #     datas=[
    #         ('venv/Lib/site-packages/mediapipe', 'mediapipe'),
    #         ('venv/Lib/site-packages/mediapipe/modules/pose_landmark/pose_landmark_*.tflite', 'mediapipe/modules/pose_landmark'),
    #         ('venv/Lib/site-packages/mediapipe/modules/pose_detection/pose_detection.tflite', 'mediapipe/modules/pose_detection'),
    #         ('app_icon.ico', '.'),
    #         ('venv/Lib/site-packages/PyQt5/Qt/plugins', 'PyQt5/Qt/plugins'),
    #         ('venv/Lib/site-packages/cv2/data', 'cv2/data'),
    #         ('config.py', '.'),
    #         ('utils.py', '.'),
    #         ('advanced_exercise_analyzer.py', '.'),
    #         ('workout_history.db', '.') if os.path.exists('workout_history.db') else None,
    #     ],
    #     hiddenimports=[
    #         'mediapipe',
    #         'mediapipe.python',
    #         'mediapipe.python.solutions',
    #         'mediapipe.python.solutions.pose',
    #         'cv2',
    #         'numpy',
    #         'PyQt5',
    #         'PyQt5.QtWidgets',
    #         'PyQt5.QtGui',
    #         'PyQt5.QtCore',
    #         'matplotlib',
    #         'pyttsx3',
    #         'sqlite3',
    #         'sklearn.utils._cython_blas',
    #         'sklearn.neighbors.typedefs',
    #         'sklearn.neighbors.quad_tree',
    #         'sklearn.tree._utils',
    #     ],
    #     hookspath=[],
    #     hooksconfig={{}},
    #     runtime_hooks=[],
    #     excludes=['tkinter', 'unittest', 'email', 'http', 'urllib'],
    #     win_no_prefer_redirects=False,
    #     win_private_assemblies=False,
    #     cipher=block_cipher,
    #     noarchive=False,
    # )

    # pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

    # exe = EXE(
    #     pyz,
    #     a.scripts,
    #     a.binaries,
    #     a.zipfiles,
    #     a.datas,
    #     [],
    #     name='{self.app_name}',
    #     debug=False,
    #     bootloader_ignore_signals=False,
    #     strip=False,
    #     upx=True,
    #     upx_exclude=[],
    #     runtime_tmpdir=None,
    #     console=True,
    #     disable_windowed_traceback=False,
    #     argv_emulation=False,
    #     target_arch=None,
    #     codesign_identity=None,
    #     entitlements_file=None,
    #     icon='{self.icon_file}',
    # )

    # # macOS app bundle
    # {"app = BUNDLE(exe, name=f'{self.app_name}.app', icon='{self.icon_file}', bundle_identifier='com.poseestimation.aifitnesstrainer')" if self.current_os == 'darwin' else ""}
    # '''
    #     with open(f"{self.app_name}.spec", 'w') as f:
    #         f.write(spec_content.strip())

    #     print(f"✅ Created spec file: {self.app_name}.spec")
        
        
    def create_spec_file(self):
        """Create PyInstaller spec file with custom settings"""
        spec_content = f'''
    # -*- mode: python ; coding: utf-8 -*-
    
    block_cipher = None
    
    a = Analysis(
        ['{self.main_script}'],
        pathex=[],
        binaries=[
            ('venv/Lib/site-packages/cv2/opencv_videoio_ffmpeg*.dll', 'cv2'),  # FFmpeg for video
        ],
        datas=[
            ('venv/Lib/site-packages/mediapipe', 'mediapipe'),
            ('venv/Lib/site-packages/mediapipe/modules/pose_landmark/pose_landmark_*.tflite', 'mediapipe/modules/pose_landmark'),
            ('venv/Lib/site-packages/mediapipe/modules/pose_detection/pose_detection.tflite', 'mediapipe/modules/pose_detection'),
            ('app_icon.ico', '.'),
            ('venv/Lib/site-packages/PyQt5/Qt/plugins', 'PyQt5/Qt/plugins'),
            ('venv/Lib/site-packages/cv2/data', 'cv2/data'),
            ('config.py', '.'),
            ('utils.py', '.'),
            ('advanced_exercise_analyzer.py', '.'),
            ('workout_history.db', '.') if os.path.exists('workout_history.db') else None,
        ],
        hiddenimports=[
            'mediapipe',
            'mediapipe.python',
            'mediapipe.python.solutions',
            'mediapipe.python.solutions.pose',
            'cv2',
            'numpy',
            'PyQt5',
            'PyQt5.QtWidgets',
            'PyQt5.QtGui',
            'PyQt5.QtCore',
            'matplotlib',
            'pyttsx3',
            'sqlite3',
            'sklearn.utils._cython_blas',
            'sklearn.neighbors.typedefs',
            'sklearn.neighbors.quad_tree',
            'sklearn.tree._utils',
        ],
        hookspath=[],
        hooksconfig={{}},
        runtime_hooks=[],
        excludes=['tkinter', 'unittest', 'email', 'http', 'urllib'],
        win_no_prefer_redirects=False,
        win_private_assemblies=False,
        cipher=block_cipher,
        noarchive=False,
    )
    
    pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)
    
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.zipfiles,
        a.datas,
        [],
        name='{self.app_name}',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=True,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=True,  # Keep console for debugging
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon='{self.icon_file}',
    )
    '''
        with open(f"{self.app_name}.spec", 'w') as f:
            f.write(spec_content.strip())
        
        print(f"✅ Created spec file: {self.app_name}.spec")    
    # def build_executable(self):
    #     """Build the executable using PyInstaller"""
    #     print("🔨 Building executable...")
        
    #     try:
    #         # Create spec file
    #         self.create_spec_file()
            
    #         # Build with PyInstaller
    #         cmd = [
    #             sys.executable, "-m", "PyInstaller",
    #             f"{self.app_name}.spec",
    #             "--clean",
    #             "--noconfirm"
    #         ]
            
    #         subprocess.run(cmd, check=True)
    #         print("✅ Executable built successfully")
    #         return True
            
    #     except subprocess.CalledProcessError as e:
    #         print(f"❌ Failed to build executable: {e}")
    #         return False
    def build_executable(self):
        """Build the executable using PyInstaller"""
        print("🔨 Building executable...")

        try:
            # Create spec file
            self.create_spec_file()

            # Build with PyInstaller
            cmd = [
                sys.executable, "-m", "PyInstaller",
                f"{self.app_name}.spec",
                "--clean",
                "--noconfirm"
            ]
            print(f"Executing PyInstaller command: {' '.join(cmd)}")
            result = subprocess.run(cmd, check=True, capture_output=True, text=True)
            print("PyInstaller output:")
            print(result.stdout)
            print("✅ Executable built successfully")
            return True
        
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to build executable: {e}")
            print(f"PyInstaller error output: {e.stderr}")
            return False
        except Exception as e:
            print(f"❌ Unexpected error during build: {e}")
            return False
    def create_installer(self):
        """Create platform-specific installer"""
        if self.current_os == 'windows':
            return self._create_windows_installer()
        elif self.current_os == 'darwin':
            return self._create_macos_installer()
        else:
            return self._create_linux_package()
    
    def _create_windows_installer(self):
        """Create Windows NSIS installer"""
        print("📦 Creating Windows installer...")
        
        nsis_script = f'''
!define APP_NAME "{self.app_name}"
!define APP_VERSION "{self.version}"
!define APP_PUBLISHER "Pose Estimation Solutions"
!define APP_EXE "{self.app_name}.exe"

Name "${{APP_NAME}}"
OutFile "${{APP_NAME}}_Setup_v${{APP_VERSION}}.exe"
InstallDir "$PROGRAMFILES64\\${{APP_NAME}}"
RequestExecutionLevel admin

Section "MainSection" SEC01
    SetOutPath "$INSTDIR"
    File /r "dist\\${{APP_EXE}}"
    
    CreateDirectory "$SMPROGRAMS\\${{APP_NAME}}"
    CreateShortCut "$SMPROGRAMS\\${{APP_NAME}}\\${{APP_NAME}}.lnk" "$INSTDIR\\${{APP_EXE}}"
    CreateShortCut "$DESKTOP\\${{APP_NAME}}.lnk" "$INSTDIR\\${{APP_EXE}}"
    
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APP_NAME}}" "DisplayName" "${{APP_NAME}}"
    WriteRegStr HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APP_NAME}}" "UninstallString" "$INSTDIR\\uninstall.exe"
    WriteUninstaller "$INSTDIR\\uninstall.exe"
SectionEnd

Section "Uninstall"
    Delete "$INSTDIR\\${{APP_EXE}}"
    Delete "$INSTDIR\\uninstall.exe"
    Delete "$SMPROGRAMS\\${{APP_NAME}}\\${{APP_NAME}}.lnk"
    Delete "$DESKTOP\\${{APP_NAME}}.lnk"
    RMDir "$SMPROGRAMS\\${{APP_NAME}}"
    RMDir "$INSTDIR"
    DeleteRegKey HKLM "Software\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\${{APP_NAME}}"
SectionEnd
'''
        
        with open(f"{self.app_name}_installer.nsi", 'w') as f:
            f.write(nsis_script)
        
        try:
            subprocess.run(['makensis', f"{self.app_name}_installer.nsi"], check=True)
            print(f"✅ Windows installer created: {self.app_name}_Setup_v{self.version}.exe")
            return True
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to create Windows installer: {e}")
            return False
    
    def _create_macos_installer(self):
        """Create macOS installer package"""
        print("📦 Creating macOS installer...")
        
        app_bundle_path = f"dist/{self.app_name}.app"
        if os.path.exists(app_bundle_path):
            print(f"✅ macOS app bundle created: {app_bundle_path}")
            
            dmg_script = f'''
#!/bin/bash
# Create DMG for {self.app_name}

hdiutil create -volname "{self.app_name}" -srcfolder "dist/{self.app_name}.app" -ov -format UDZO "{self.app_name}_v{self.version}.dmg"
echo "DMG created: {self.app_name}_v{self.version}.dmg"
'''
            
            with open("create_dmg.sh", 'w') as f:
                f.write(dmg_script)
            
            os.chmod("create_dmg.sh", 0o755)
            
            try:
                subprocess.run(['./create_dmg.sh'], check=True)
                print(f"✅ macOS DMG created: {self.app_name}_v{self.version}.dmg")
                return True
            except subprocess.CalledProcessError as e:
                print(f"❌ Failed to create macOS DMG: {e}")
                return False
        else:
            print(f"❌ App bundle not found at: {app_bundle_path}")
            return False
    
    def _create_linux_package(self):
        """Create Linux DEB package"""
        print("📦 Creating Linux DEB package...")
        
        # Create DEB package structure
        deb_root = f"{self.app_name}-{self.version}"
        deb_bin = os.path.join(deb_root, "usr", "bin")
        deb_share = os.path.join(deb_root, "usr", "share", self.app_name.lower())
        deb_desktop = os.path.join(deb_root, "usr", "share", "applications")
        
        # Create directories
        os.makedirs(deb_bin, exist_ok=True)
        os.makedirs(deb_share, exist_ok=True)
        os.makedirs(deb_desktop, exist_ok=True)
        
        # Copy executable
        src_exe = f"dist/{self.app_name}"
        if os.path.exists(src_exe):
            shutil.copy(src_exe, deb_bin)
            
            # Create desktop entry
            desktop_entry = f'''
[Desktop Entry]
Name={self.app_name}
Exec=/usr/bin/{self.app_name}
Type=Application
Terminal=false
Icon=/usr/share/{self.app_name.lower()}/{self.icon_file}
Comment=AI Fitness Trainer Application
Categories=Fitness;Health;
'''
            with open(os.path.join(deb_desktop, f"{self.app_name.lower()}.desktop"), 'w') as f:
                f.write(desktop_entry)
            
            # Copy icon
            if os.path.exists(self.icon_file):
                shutil.copy(self.icon_file, deb_share)
            
            # Create DEBIAN control file
            control_file = f'''
Package: {self.app_name.lower()}
Version: {self.version}
Section: utils
Priority: optional
Architecture: all
Depends: python3, python3-opencv, python3-pyqt5, python3-numpy, python3-matplotlib
Maintainer: Pose Estimation Solutions <contact@poseestimation.com>
Description: AI Fitness Trainer
 AI-powered fitness training application using pose estimation
'''
            os.makedirs(os.path.join(deb_root, "DEBIAN"), exist_ok=True)
            with open(os.path.join(deb_root, "DEBIAN", "control"), 'w') as f:
                f.write(control_file)
            
            try:
                subprocess.run(['dpkg-deb', '--build', deb_root], check=True)
                print(f"✅ Linux DEB package created: {deb_root}.deb")
                return True
            except subprocess.CalledProcessError as e:
                print(f"❌ Failed to create Linux DEB package: {e}")
                return False
        else:
            print(f"❌ Executable not found at: {src_exe}")
            return False

# def main():
#     """Main deployment function"""
#     parser = argparse.ArgumentParser(description="Deploy AI Fitness Trainer")
#     parser.add_argument('--skip-deps', action='store_true', help='Skip dependency installation')
#     parser.add_argument('--skip-build', action='store_true', help='Skip executable build')
#     parser.add_argument('--skip-installer', action='store_true', help='Skip installer creation')
#     args = parser.parse_args()
    
#     deployer = AppDeployer()
    
#     # Check dependencies
#     if not deployer.check_dependencies():
#         sys.exit(1)
    
#     # Install dependencies
#     if not args.skip_deps:
#         if not deployer.install_dependencies():
#             sys.exit(1)
    
#     # Build executable
#     if not args.skip_build:
#         if not deployer.build_executable():
#             sys.exit(1)
    
#     # Create installer
#     if not args.skip_installer:
#         if not deployer.create_installer():
#             sys.exit(1)
    
#     print("🎉 Deployment completed successfully!")

# if __name__ == "__main__":
#     main()

def main():
    """Main deployment function"""
    parser = argparse.ArgumentParser(description="Deploy AI Fitness Trainer")
    parser.add_argument('--skip-deps', action='store_true', help='Skip dependency installation')
    parser.add_argument('--skip-build', action='store_true', help='Skip executable build')
    parser.add_argument('--skip-installer', action='store_true', help='Skip installer creation')
    args = parser.parse_args()
    
    deployer = AppDeployer()
    
    # Check dependencies
    if not deployer.check_dependencies(skip_installer=args.skip_installer):
        sys.exit(1)
    
    # Install dependencies
    if not args.skip_deps:
        if not deployer.install_dependencies():
            sys.exit(1)
    
    # Build executable
    if not args.skip_build:
        if not deployer.build_executable():
            sys.exit(1)
    
    # Create installer
    if not args.skip_installer:
        if not deployer.create_installer():
            sys.exit(1)
    
    print("🎉 Deployment completed successfully!")