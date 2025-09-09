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
        self.main_script = "pose_estimation_app.py"
        self.icon_file = "app_icon.ico"
        self.current_os = platform.system().lower()
        
    def check_dependencies(self):
        """Check if all required tools are installed"""
        required_tools = ['pip', 'python']
        
        if self.current_os == 'windows':
            required_tools.extend(['pyinstaller'])
        elif self.current_os == 'darwin':  # macOS
            required_tools.extend(['pyinstaller'])
        else:  # Linux
            required_tools.extend(['pyinstaller'])
        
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
    
    def create_spec_file(self):
        """Create PyInstaller spec file with custom settings"""
        spec_content = f'''
# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

a = Analysis(
    ['{self.main_script}'],
    pathex=[],
    binaries=[],
    datas=[
        ('venv/Lib/site-packages/mediapipe', 'mediapipe'),
        ('{self.icon_file}', '.'),
    ],
    hiddenimports=[
        'mediapipe',
        'cv2',
        'numpy',
        'PyQt5',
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
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon='{self.icon_file}',
)

# macOS app bundle
{"app = BUNDLE(exe, name=f'{self.app_name}.app', icon='{self.icon_file}', bundle_identifier='com.poseestimation.aifitnesstrainer')" if self.current_os == 'darwin' else ""}
'''
        
        with open(f"{self.app_name}.spec", 'w') as f:
            f.write(spec_content.strip())
        
        print(f"✅ Created spec file: {self.app_name}.spec")
    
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
            
            subprocess.run(cmd, check=True)
            print("✅ Executable built successfully")
            return True
            
        except subprocess.CalledProcessError as e:
            print(f"❌ Failed to build executable: {e}")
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
        
        print("✅ NSIS installer script created")
        print("   Run with: makensis AI_Fitness_Trainer_installer.nsi")
        return True
    
    def _create_macos_installer(self):
        """Create macOS installer package"""
        print("📦 Creating macOS installer...")
        
        # Create .app bundle info
        app_bundle_path = f"dist/{self.app_name}.app"
        if os.path.exists(app_bundle_path):
            print(f"✅ macOS app bundle created: {app_bundle_path}")
            
            # Create DMG instructions
            dmg_script = f'''
#!/bin/bash
# Create DMG for {self.app_name}

hdiutil create -volname "{self.app_name}" -srcfolder "dist/{self.app_name}.app" -ov -format UDZO "{self.app_name}_v{self.version}.dmg"
echo "DMG created: {self.app_name}_v{self.version}.dmg"
'''
            
            with open("create_dmg.sh", 'w') as f:
                f.write(dmg_script)
            
            os.chmod("create_dmg.sh", 0o755)
            print("✅ DMG creation script ready: ./create_dmg.sh")
            return True
        else:
            print("❌ App bundle not found")
            return False
    
    def _create_linux_package(self):
        """Create Linux AppImage or DEB package"""
        print("📦 Creating Linux package...")
        
        # Create AppImage structure
        appdir = f"{self.app_name}.AppDir"
        os.makedirs(appdir, exist_ok=True)
        os.makedirs(f"{appdir}/usr/bin", exist_ok=True)
        os.makedirs(f"{appdir}/usr/share/applications", exist_ok=True)
        os.makedirs(f"{appdir}/usr/share/icons", exist_ok=True)
        
        # Copy executable
        if os.path.exists(f"dist/{self.app_name}"):
            shutil.copy(f"dist/{self.app_name}", f"{appdir}/usr/bin/")
            
            # Create desktop file
            desktop_content = f'''[Desktop Entry]
Type=Application
Name={self.app_name}
Exec={self.app_name}
Icon={self.app_name}
Categories=Health;Sports;
'''
            
            with open(f"{appdir}/usr/share/applications/{self.app_name}.desktop", 'w') as f:
                f.write(desktop_content)
            
            # Copy icon if exists
            if os.path.exists(self.icon_file):
                shutil.copy(self.icon_file, f"{appdir}/usr/share/icons/")
            
            print(f"✅ AppImage structure created: {appdir}")
            print("   Use appimagetool to create AppImage")
            return True
        else:
            print("❌ Linux executable not found")
            return False
    
    def deploy(self, create_installer=False):
        """Complete deployment process"""
        print(f"🚀 Starting deployment for {self.current_os}")
        
        steps = [
            ("Checking dependencies", self.check_dependencies),
            ("Installing dependencies", self.install_dependencies),
            ("Building executable", self.build_executable),
        ]
        
        if create_installer:
            steps.append(("Creating installer", self.create_installer))
        
        for step_name, step_func in steps:
            print(f"\n{step_name}...")
            if not step_func():
                print(f"❌ Deployment failed at: {step_name}")
                return False
        
        print("\n🎉 Deployment completed successfully!")
        
        # Show final instructions
        self._show_final_instructions()
        return True
    
    def _show_final_instructions(self):
        """Show platform-specific final instructions"""
        print("\n" + "="*50)
        print("DEPLOYMENT COMPLETE")
        print("="*50)
        
        if self.current_os == 'windows':
            print(f"📁 Executable: dist\\{self.app_name}.exe")
            print("📦 To create installer: makensis AI_Fitness_Trainer_installer.nsi")
            
        elif self.current_os == 'darwin':
            print(f"📁 App bundle: dist/{self.app_name}.app")
            print("📦 To create DMG: ./create_dmg.sh")
            
        else:  # Linux
            print(f"📁 Executable: dist/{self.app_name}")
            print(f"📦 AppImage structure: {self.app_name}.AppDir")
            print("📦 To create AppImage: appimagetool AI_Fitness_Trainer.AppDir")
        
        print("\nNext steps:")
        print("1. Test the executable on target systems")
        print("2. Create installer/package for distribution")
        print("3. Upload to distribution platforms")

