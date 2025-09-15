from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import os
import cv2
import numpy as np
import pandas as pd
import datetime
import time
import json
import csv
import io
from werkzeug.utils import secure_filename
from PIL import Image
import base64
import glob

# Import existing modules
import takeImage
import trainImage
import automaticAttedance
import show_attendance

# Import demo configuration
from config_demo import DemoConfig

app = Flask(__name__)
CORS(app)

# Configuration
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Ensure all required directories exist
DemoConfig.ensure_directories()

# Global variables for face recognition
recognizer = None
face_cascade = None
student_df = None

def initialize_face_recognition():
    """Initialize face recognition components"""
    global recognizer, face_cascade, student_df
    
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        if os.path.exists(DemoConfig.TRAIN_IMAGE_LABEL_PATH):
            recognizer.read(DemoConfig.TRAIN_IMAGE_LABEL_PATH)
        
        face_cascade = cv2.CascadeClassifier(DemoConfig.HAARCASCADE_PATH)
        
        # Load students from CSV (fallback mode)
        if os.path.exists(DemoConfig.STUDENT_DETAIL_PATH):
            student_df = pd.read_csv(DemoConfig.STUDENT_DETAIL_PATH)
        else:
            student_df = pd.DataFrame(columns=['Enrollment', 'Name'])
            
    except Exception as e:
        print(f"Error initializing face recognition: {e}")
        student_df = pd.DataFrame(columns=['Enrollment', 'Name'])

def text_to_speech(user_text):
    """Text to speech function (placeholder)"""
    print(f"TTS: {user_text}")

@app.route('/')
def index():
    """Serve the main page"""
    return render_template('index.html')

@app.route('/api/dashboard')
def get_dashboard_data():
    """Get dashboard statistics and data"""
    try:
        # Count total students
        total_students = 0
        if os.path.exists(DemoConfig.STUDENT_DETAIL_PATH):
            df = pd.read_csv(DemoConfig.STUDENT_DETAIL_PATH)
            total_students = len(df)
        
        # Count today's attendance
        today = datetime.datetime.now().strftime("%Y-%m-%d")
        today_attendance = 0
        
        # Count total subjects
        total_subjects = 0
        if os.path.exists(DemoConfig.ATTENDANCE_PATH):
            subjects = [d for d in os.listdir(DemoConfig.ATTENDANCE_PATH) 
                       if os.path.isdir(os.path.join(DemoConfig.ATTENDANCE_PATH, d))]
            total_subjects = len(subjects)
            
            # Count today's attendance
            for subject in subjects:
                subject_path = os.path.join(DemoConfig.ATTENDANCE_PATH, subject)
                files = glob.glob(f"{subject_path}/{subject}_{today}_*.csv")
                for file in files:
                    try:
                        df = pd.read_csv(file)
                        today_attendance += len(df)
                    except:
                        pass
        
        # Calculate attendance rate (placeholder)
        attendance_rate = 85 if total_students > 0 else 0
        
        # Generate chart data (last 7 days)
        chart_data = {
            'labels': [],
            'values': []
        }
        
        for i in range(7):
            date = (datetime.datetime.now() - datetime.timedelta(days=6-i)).strftime("%Y-%m-%d")
            chart_data['labels'].append(date)
            
            # Count attendance for this date
            daily_attendance = 0
            if os.path.exists(DemoConfig.ATTENDANCE_PATH):
                for subject in os.listdir(DemoConfig.ATTENDANCE_PATH):
                    subject_path = os.path.join(DemoConfig.ATTENDANCE_PATH, subject)
                    if os.path.isdir(subject_path):
                        files = glob.glob(f"{subject_path}/{subject}_{date}_*.csv")
                        for file in files:
                            try:
                                df = pd.read_csv(file)
                                daily_attendance += len(df)
                            except:
                                pass
            
            chart_data['values'].append(daily_attendance)
        
        # Recent activity (placeholder)
        recent_activity = [
            {
                'icon': 'fas fa-user-plus',
                'title': 'New student registered',
                'time': '2 hours ago'
            },
            {
                'icon': 'fas fa-camera',
                'title': 'Attendance taken for Mathematics',
                'time': '3 hours ago'
            },
            {
                'icon': 'fas fa-chart-bar',
                'title': 'Weekly report generated',
                'time': '1 day ago'
            }
        ]
        
        return jsonify({
            'totalStudents': total_students,
            'todayAttendance': today_attendance,
            'totalSubjects': total_subjects,
            'attendanceRate': attendance_rate,
            'chartData': chart_data,
            'recentActivity': recent_activity
        })
        
    except Exception as e:
        print(f"Dashboard error: {e}")
        # Fallback to basic stats
        return jsonify({
            'totalStudents': 0,
            'todayAttendance': 0,
            'totalSubjects': 0,
            'attendanceRate': 0,
            'chartData': {'labels': [], 'values': []},
            'recentActivity': []
        })

@app.route('/api/subjects')
def get_subjects():
    """Get list of subjects"""
    try:
        subjects = []
        if os.path.exists(DemoConfig.ATTENDANCE_PATH):
            subjects = [d for d in os.listdir(DemoConfig.ATTENDANCE_PATH) 
                       if os.path.isdir(os.path.join(DemoConfig.ATTENDANCE_PATH, d))]
        return jsonify(subjects)
    except Exception as e:
        print(f"Subjects error: {e}")
        return jsonify([])

@app.route('/api/capture-image', methods=['POST'])
def capture_image():
    """Capture and save student image"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        file = request.files['image']
        enrollment = request.form.get('enrollment')
        name = request.form.get('name')
        image_number = request.form.get('imageNumber', '1')
        
        if not enrollment or not name:
            return jsonify({'error': 'Enrollment and name required'}), 400
        
        # Create directory for student
        directory = f"{enrollment}_{name}"
        path = os.path.join(DemoConfig.TRAIN_IMAGE_PATH, directory)
        os.makedirs(path, exist_ok=True)
        
        # Save image
        filename = f"{name}_{enrollment}_{image_number}.jpg"
        filepath = os.path.join(path, filename)
        file.save(filepath)
        
        # Add to student details if not exists
        if os.path.exists(DemoConfig.STUDENT_DETAIL_PATH):
            df = pd.read_csv(DemoConfig.STUDENT_DETAIL_PATH)
            if enrollment not in df['Enrollment'].values:
                new_row = pd.DataFrame({'Enrollment': [enrollment], 'Name': [name]})
                df = pd.concat([df, new_row], ignore_index=True)
                df.to_csv(DemoConfig.STUDENT_DETAIL_PATH, index=False)
        else:
            df = pd.DataFrame({'Enrollment': [enrollment], 'Name': [name]})
            df.to_csv(DemoConfig.STUDENT_DETAIL_PATH, index=False)
        
        return jsonify({'success': True, 'message': 'Image saved successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/train-model', methods=['POST'])
def train_model():
    """Train the face recognition model"""
    try:
        # Use existing training function
        message = type('obj', (object,), {'configure': lambda self, **kwargs: None})()
        
        trainImage.TrainImage(
            DemoConfig.HAARCASCADE_PATH,
            DemoConfig.TRAIN_IMAGE_PATH,
            DemoConfig.TRAIN_IMAGE_LABEL_PATH,
            message,
            text_to_speech
        )
        
        # Reinitialize recognizer
        initialize_face_recognition()
        
        return jsonify({'success': True, 'message': 'Model trained successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/register-student', methods=['POST'])
def register_student():
    """Register a new student"""
    try:
        data = request.get_json()
        enrollment = data.get('enrollment')
        name = data.get('name')
        subject = data.get('subject', '')
        
        if not enrollment or not name:
            return jsonify({'error': 'Enrollment and name required'}), 400
        
        # Add to student details
        if os.path.exists(DemoConfig.STUDENT_DETAIL_PATH):
            df = pd.read_csv(DemoConfig.STUDENT_DETAIL_PATH)
            if enrollment not in df['Enrollment'].values:
                new_row = pd.DataFrame({'Enrollment': [enrollment], 'Name': [name]})
                df = pd.concat([df, new_row], ignore_index=True)
                df.to_csv(DemoConfig.STUDENT_DETAIL_PATH, index=False)
        else:
            df = pd.DataFrame({'Enrollment': [enrollment], 'Name': [name]})
            df.to_csv(DemoConfig.STUDENT_DETAIL_PATH, index=False)
        
        return jsonify({'success': True, 'message': 'Student registered successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/recognize-face', methods=['POST'])
def recognize_face():
    """Recognize face from uploaded image"""
    try:
        if 'image' not in request.files:
            return jsonify({'error': 'No image provided'}), 400
        
        file = request.files['image']
        subject = request.form.get('subject', '')
        
        # Read image
        image_bytes = file.read()
        nparr = np.frombuffer(image_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return jsonify({'error': 'Invalid image'}), 400
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = face_cascade.detectMultiScale(gray, 1.2, 5)
        
        if len(faces) == 0:
            return jsonify({'recognized': False, 'message': 'No face detected'})
        
        # Get the largest face
        largest_face = max(faces, key=lambda x: x[2] * x[3])
        x, y, w, h = largest_face
        
        # Recognize face
        if recognizer is not None:
            face_roi = gray[y:y+h, x:x+w]
            id, confidence = recognizer.predict(face_roi)
            
            if confidence < 70:  # Threshold for recognition
                # Get student info
                if student_df is not None and not student_df.empty:
                    student_info = student_df[student_df['Enrollment'] == id]
                    if not student_info.empty:
                        student = {
                            'enrollment': str(id),
                            'name': student_info.iloc[0]['Name']
                        }
                        
                        return jsonify({
                            'recognized': True,
                            'student': student,
                            'confidence': float(confidence),
                            'faceBox': {
                                'x': int(x),
                                'y': int(y),
                                'width': int(w),
                                'height': int(h)
                            }
                        })
        
        return jsonify({'recognized': False, 'message': 'Face not recognized'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/save-attendance', methods=['POST'])
def save_attendance():
    """Save attendance data"""
    try:
        data = request.get_json()
        subject = data.get('subject')
        attendance_records = data.get('attendance', [])
        
        if not subject or not attendance_records:
            return jsonify({'error': 'Subject and attendance data required'}), 400
        
        # Create subject directory
        subject_path = os.path.join(DemoConfig.ATTENDANCE_PATH, subject)
        os.makedirs(subject_path, exist_ok=True)
        
        # Generate filename with timestamp
        now = datetime.datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        time_str = now.strftime("%H-%M-%S")
        filename = f"{subject}_{date_str}_{time_str}.csv"
        filepath = os.path.join(subject_path, filename)
        
        # Save attendance data
        df = pd.DataFrame(attendance_records)
        df.to_csv(filepath, index=False)
        
        return jsonify({'success': True, 'message': 'Attendance saved successfully'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/records')
def get_records():
    """Get attendance records"""
    try:
        subject = request.args.get('subject')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        records = []
        
        if os.path.exists(DemoConfig.ATTENDANCE_PATH):
            subjects_to_check = [subject] if subject else os.listdir(DemoConfig.ATTENDANCE_PATH)
            
            for subj in subjects_to_check:
                subject_path = os.path.join(DemoConfig.ATTENDANCE_PATH, subj)
                if os.path.isdir(subject_path):
                    # Get all CSV files in subject directory
                    csv_files = glob.glob(f"{subject_path}/*.csv")
                    
                    for file in csv_files:
                        try:
                            df = pd.read_csv(file)
                            
                            # Filter by date if specified
                            if start_date or end_date:
                                # Extract date from filename
                                filename = os.path.basename(file)
                                if '_' in filename:
                                    date_part = filename.split('_')[1]
                                    if start_date and date_part < start_date:
                                        continue
                                    if end_date and date_part > end_date:
                                        continue
                            
                            # Convert to records format
                            for _, row in df.iterrows():
                                record = {
                                    'enrollment': str(row.get('Enrollment', '')),
                                    'name': str(row.get('Name', '')),
                                    'subject': subj,
                                    'date': datetime.datetime.now().strftime("%Y-%m-%d"),
                                    'time': datetime.datetime.now().strftime("%H:%M:%S")
                                }
                                records.append(record)
                                
                        except Exception as e:
                            print(f"Error reading file {file}: {e}")
                            continue
        
        return jsonify(records)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/export')
def export_records():
    """Export attendance records as CSV"""
    try:
        subject = request.args.get('subject')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        records = []
        
        if os.path.exists(DemoConfig.ATTENDANCE_PATH):
            subjects_to_check = [subject] if subject else os.listdir(DemoConfig.ATTENDANCE_PATH)
            
            for subj in subjects_to_check:
                subject_path = os.path.join(DemoConfig.ATTENDANCE_PATH, subj)
                if os.path.isdir(subject_path):
                    csv_files = glob.glob(f"{subject_path}/*.csv")
                    
                    for file in csv_files:
                        try:
                            df = pd.read_csv(file)
                            
                            # Filter by date if specified
                            if start_date or end_date:
                                filename = os.path.basename(file)
                                if '_' in filename:
                                    date_part = filename.split('_')[1]
                                    if start_date and date_part < start_date:
                                        continue
                                    if end_date and date_part > end_date:
                                        continue
                            
                            for _, row in df.iterrows():
                                record = {
                                    'Enrollment': str(row.get('Enrollment', '')),
                                    'Name': str(row.get('Name', '')),
                                    'Subject': subj,
                                    'Date': datetime.datetime.now().strftime("%Y-%m-%d"),
                                    'Time': datetime.datetime.now().strftime("%H:%M:%S")
                                }
                                records.append(record)
                                
                        except Exception as e:
                            print(f"Error reading file {file}: {e}")
                            continue
        
        # Create CSV
        output = io.StringIO()
        if records:
            df = pd.DataFrame(records)
            df.to_csv(output, index=False)
        
        # Return CSV file
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name=f'attendance_export_{datetime.datetime.now().strftime("%Y%m%d")}.csv'
        )
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize face recognition
    initialize_face_recognition()
    
    print("=" * 60)
    print("Class Vision - Professional Attendance Management System")
    print("=" * 60)
    print("🚀 Starting the application...")
    print("📱 Web Interface: http://localhost:5000")
    print("🎯 Features:")
    print("   • Professional web interface")
    print("   • Face recognition attendance")
    print("   • Real-time dashboard")
    print("   • Data export capabilities")
    print("   • Mobile responsive design")
    print("=" * 60)
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)
