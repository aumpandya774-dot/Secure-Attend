#!/usr/bin/env python3
"""
Class Vision - Web Application Launcher
Attendance Management System using Face Recognition
"""

import os
import sys
import subprocess
import webbrowser
import time
from threading import Timer

def check_dependencies():
    """Check if required packages are installed"""
    required_packages = [
        'flask', 'flask_cors', 'opencv-python', 'numpy', 
        'pandas', 'pillow', 'pyttsx3'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("Missing required packages:")
        for package in missing_packages:
            print(f"  - {package}")
        print("\nInstalling missing packages...")
        
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing_packages)
            print("All packages installed successfully!")
        except subprocess.CalledProcessError:
            print("Error installing packages. Please run:")
            print(f"pip install {' '.join(missing_packages)}")
            return False
    
    return True

def open_browser():
    """Open browser after a short delay"""
    time.sleep(2)
    webbrowser.open('http://localhost:5000')

def main():
    """Main function to start the web application"""
    print("=" * 60)
    print("Class Vision - Attendance Management System")
    print("Web Application Launcher")
    print("=" * 60)
    
    # Check dependencies
    if not check_dependencies():
        print("Failed to install dependencies. Exiting.")
        return
    
    # Check if required directories exist
    required_dirs = ['TrainingImage', 'TrainingImageLabel', 'StudentDetails', 'Attendance']
    for directory in required_dirs:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"Created directory: {directory}")
    
    # Check if required files exist
    required_files = ['haarcascade_frontalface_default.xml']
    for file in required_files:
        if not os.path.exists(file):
            print(f"Warning: {file} not found. Please ensure it's in the project directory.")
    
    print("\nStarting web application...")
    print("The application will be available at: http://localhost:5000")
    print("Press Ctrl+C to stop the server")
    print("-" * 60)
    
    # Open browser after delay
    Timer(3.0, open_browser).start()
    
    # Start Flask app
    try:
        from app import app
        app.run(debug=False, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\nShutting down server...")
    except Exception as e:
        print(f"Error starting server: {e}")
        print("Please check if port 5000 is available and try again.")

if __name__ == '__main__':
    main()
