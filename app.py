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

# Import Supabase integration
from database.models import SupabaseService
from config import Config

app = Flask(__name__)
CORS(app)

# Configuration
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Ensure all required directories exist
Config.ensure_directories()

# Initialize Supabase service
db_service = SupabaseService()

# Global variables for face recognition
recognizer = None
face_cascade = None
student_df = None

def initialize_face_recognition():
    """Initialize face recognition components"""
    global recognizer, face_cascade, student_df
    
    try:
        recognizer = cv2.face.LBPHFaceRecognizer_create()
        if os.path.exists(Config.TRAIN_IMAGE_LABEL_PATH):
            recognizer.read(Config.TRAIN_IMAGE_LABEL_PATH)
        
        face_cascade = cv2.CascadeClassifier(Config.HAARCASCADE_PATH)
        
        # Load students from Supabase instead of CSV
        students = db_service.get_all_students()
        if students:
            student_df = pd.DataFrame(students)
            # Rename columns to match original format
            if 'enrollment_number' in student_df.columns:
                student_df = student_df.rename(columns={'enrollment_number': 'Enrollment', 'name': 'Name'})
        else:
            student_df = pd.DataFrame(columns=['Enrollment', 'Name'])
            
    except Exception as e:
        print(f"Error initializing face recognition: {e}")
        # Fallback to CSV if Supabase fails
        if os.path.exists(Config.STUDENT_DETAIL_PATH):
            student_df = pd.read_csv(Config.STUDENT_DETAIL_PATH)
        else:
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
        # Get dashboard stats from Supabase
        stats = db_service.get_dashboard_stats()
        
        # Get chart data from Supabase
        chart_data = db_service.get_chart_data(days=7)
        
        # Recent activity (placeholder - can be enhanced with real data)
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
            'totalStudents': stats['total_students'],
            'todayAttendance': stats['today_attendance'],
            'totalSubjects': stats['total_subjects'],
            'attendanceRate': stats['attendance_rate'],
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
        subjects = db_service.get_all_subjects()
        subject_names = [subject['name'] for subject in subjects]
        return jsonify(subject_names)
    except Exception as e:
        print(f"Subjects error: {e}")
        # Fallback to file system
        subjects = []
        if os.path.exists(Config.ATTENDANCE_PATH):
            subjects = [d for d in os.listdir(Config.ATTENDANCE_PATH) 
                       if os.path.isdir(os.path.join(Config.ATTENDANCE_PATH, d))]
        return jsonify(subjects)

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
        
        # Create directory for student (for local storage)
        directory = f"{enrollment}_{name}"
        path = os.path.join(Config.TRAIN_IMAGE_PATH, directory)
        os.makedirs(path, exist_ok=True)
        
        # Save image locally
        filename = f"{name}_{enrollment}_{image_number}.jpg"
        filepath = os.path.join(path, filename)
        file.save(filepath)
        
        # Save to Supabase
        try:
            # Get or create student in Supabase
            student = db_service.get_student_by_enrollment(enrollment)
            if not student:
                student = db_service.create_student(enrollment, name)
            
            if student:
                # Save image info to Supabase
                with open(filepath, 'rb') as img_file:
                    image_data = img_file.read()
                db_service.save_student_image(student['id'], filepath, image_data, True)
        except Exception as db_error:
            print(f"Supabase error: {db_error}")
            # Continue with local storage
        
        # Fallback: Add to CSV if Supabase fails
        try:
            if os.path.exists(Config.STUDENT_DETAIL_PATH):
                df = pd.read_csv(Config.STUDENT_DETAIL_PATH)
                if enrollment not in df['Enrollment'].values:
                    new_row = pd.DataFrame({'Enrollment': [enrollment], 'Name': [name]})
                    df = pd.concat([df, new_row], ignore_index=True)
                    df.to_csv(Config.STUDENT_DETAIL_PATH, index=False)
            else:
                df = pd.DataFrame({'Enrollment': [enrollment], 'Name': [name]})
                df.to_csv(Config.STUDENT_DETAIL_PATH, index=False)
        except Exception as csv_error:
            print(f"CSV fallback error: {csv_error}")
        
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
            Config.HAARCASCADE_PATH,
            Config.TRAIN_IMAGE_PATH,
            Config.TRAIN_IMAGE_LABEL_PATH,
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
        
        # Register in Supabase
        try:
            student = db_service.create_student(enrollment, name, subject=subject)
            if student:
                # Create subject if it doesn't exist
                if subject:
                    existing_subject = db_service.get_subject_by_name(subject)
                    if not existing_subject:
                        db_service.create_subject(subject)
                
                return jsonify({'success': True, 'message': 'Student registered successfully'})
        except Exception as db_error:
            print(f"Supabase error: {db_error}")
        
        # Fallback to CSV
        try:
            if os.path.exists(Config.STUDENT_DETAIL_PATH):
                df = pd.read_csv(Config.STUDENT_DETAIL_PATH)
                if enrollment not in df['Enrollment'].values:
                    new_row = pd.DataFrame({'Enrollment': [enrollment], 'Name': [name]})
                    df = pd.concat([df, new_row], ignore_index=True)
                    df.to_csv(Config.STUDENT_DETAIL_PATH, index=False)
            else:
                df = pd.DataFrame({'Enrollment': [enrollment], 'Name': [name]})
                df.to_csv(Config.STUDENT_DETAIL_PATH, index=False)
            
            return jsonify({'success': True, 'message': 'Student registered successfully (CSV fallback)'})
        except Exception as csv_error:
            print(f"CSV fallback error: {csv_error}")
            return jsonify({'error': 'Failed to register student'}), 500
        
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
        
        # Get or create subject in Supabase
        subject_obj = db_service.get_subject_by_name(subject)
        if not subject_obj:
            subject_obj = db_service.create_subject(subject)
        
        if not subject_obj:
            return jsonify({'error': 'Failed to create subject'}), 500
        
        # Save attendance records to Supabase
        saved_count = 0
        for record in attendance_records:
            try:
                # Get student by enrollment
                student = db_service.get_student_by_enrollment(record.get('enrollment'))
                if student:
                    # Parse time
                    attendance_time = datetime.datetime.strptime(record.get('time', '12:00:00'), '%H:%M:%S').time()
                    attendance_date = datetime.date.today()
                    
                    # Create attendance record
                    db_service.create_attendance_record(
                        student['id'],
                        subject_obj['id'],
                        attendance_date,
                        attendance_time,
                        'present',
                        record.get('confidence', None)
                    )
                    saved_count += 1
            except Exception as record_error:
                print(f"Error saving record: {record_error}")
                continue
        
        # Fallback: Save to CSV
        try:
            subject_path = os.path.join(Config.ATTENDANCE_PATH, subject)
            os.makedirs(subject_path, exist_ok=True)
            
            now = datetime.datetime.now()
            date_str = now.strftime("%Y-%m-%d")
            time_str = now.strftime("%H-%M-%S")
            filename = f"{subject}_{date_str}_{time_str}.csv"
            filepath = os.path.join(subject_path, filename)
            
            df = pd.DataFrame(attendance_records)
            df.to_csv(filepath, index=False)
        except Exception as csv_error:
            print(f"CSV fallback error: {csv_error}")
        
        return jsonify({
            'success': True, 
            'message': f'Attendance saved successfully. {saved_count} records saved to database.'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/records')
def get_records():
    """Get attendance records"""
    try:
        subject = request.args.get('subject')
        start_date = request.args.get('start_date')
        end_date = request.args.get('end_date')
        
        # Parse dates
        start_date_obj = None
        end_date_obj = None
        if start_date:
            start_date_obj = datetime.datetime.strptime(start_date, '%Y-%m-%d').date()
        if end_date:
            end_date_obj = datetime.datetime.strptime(end_date, '%Y-%m-%d').date()
        
        # Get subject ID if subject is specified
        subject_id = None
        if subject:
            subject_obj = db_service.get_subject_by_name(subject)
            if subject_obj:
                subject_id = subject_obj['id']
        
        # Get records from Supabase
        try:
            records = db_service.get_attendance_summary(subject_id, start_date_obj, end_date_obj)
            return jsonify(records)
        except Exception as db_error:
            print(f"Supabase error: {db_error}")
        
        # Fallback to CSV files
        records = []
        if os.path.exists(Config.ATTENDANCE_PATH):
            subjects_to_check = [subject] if subject else os.listdir(Config.ATTENDANCE_PATH)
            
            for subj in subjects_to_check:
                subject_path = os.path.join(Config.ATTENDANCE_PATH, subj)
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
        
        # Get records (reuse the logic from get_records)
        records = []
        
        if os.path.exists(attendance_path):
            subjects_to_check = [subject] if subject else os.listdir(attendance_path)
            
            for subj in subjects_to_check:
                subject_path = os.path.join(attendance_path, subj)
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
    
    # Run the app
    app.run(debug=True, host='0.0.0.0', port=5000)
