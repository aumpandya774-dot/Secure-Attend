import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    """Configuration class for the application"""
    
    # Supabase Configuration
    SUPABASE_URL = os.getenv('SUPABASE_URL', 'https://your-project.supabase.co')
    SUPABASE_KEY = os.getenv('SUPABASE_KEY', 'your-anon-key')
    SUPABASE_SERVICE_ROLE_KEY = os.getenv('SUPABASE_SERVICE_ROLE_KEY', 'your-service-role-key')
    
    # Flask Configuration
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    FLASK_DEBUG = os.getenv('FLASK_DEBUG', 'True').lower() == 'true'
    
    # Database Configuration
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///attendance.db')
    
    # File paths (same as original project)
    HAARCASCADE_PATH = "haarcascade_frontalface_default.xml"
    TRAIN_IMAGE_LABEL_PATH = "./TrainingImageLabel/Trainner.yml"
    TRAIN_IMAGE_PATH = "TrainingImage"
    STUDENT_DETAIL_PATH = "./StudentDetails/studentdetails.csv"
    ATTENDANCE_PATH = "Attendance"
    
    # Ensure directories exist
    @staticmethod
    def ensure_directories():
        """Ensure all required directories exist"""
        directories = [
            Config.TRAIN_IMAGE_PATH,
            "TrainingImageLabel",
            "StudentDetails",
            Config.ATTENDANCE_PATH,
            "uploads"
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
