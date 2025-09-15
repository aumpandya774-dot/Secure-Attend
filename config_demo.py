# Demo configuration for Class Vision
# This allows the app to run without Supabase setup

import os

class DemoConfig:
    """Demo configuration that works without Supabase"""
    
    # Supabase Configuration (demo values)
    SUPABASE_URL = 'https://demo.supabase.co'
    SUPABASE_KEY = 'demo-key'
    SUPABASE_SERVICE_ROLE_KEY = 'demo-service-key'
    
    # Flask Configuration
    SECRET_KEY = 'demo-secret-key'
    FLASK_ENV = 'development'
    FLASK_DEBUG = True
    
    # Database Configuration (fallback)
    DATABASE_URL = 'sqlite:///attendance.db'
    
    # File paths (same as original project)
    HAARCASCADE_PATH = "haarcascade_frontalface_default.xml"
    TRAIN_IMAGE_LABEL_PATH = "./TrainingImageLabel/Trainner.yml"
    TRAIN_IMAGE_PATH = "TrainingImage"
    STUDENT_DETAIL_PATH = "./StudentDetails/studentdetails.csv"
    ATTENDANCE_PATH = "Attendance"
    
    @staticmethod
    def ensure_directories():
        """Ensure all required directories exist"""
        directories = [
            DemoConfig.TRAIN_IMAGE_PATH,
            "TrainingImageLabel",
            "StudentDetails",
            DemoConfig.ATTENDANCE_PATH,
            "uploads"
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
