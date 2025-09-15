# Class Vision - Professional Attendance Management System

[![forthebadge made-with-python](http://ForTheBadge.com/images/badges/made-with-python.svg)](https://www.python.org/)                 
[![Python 3.9](https://img.shields.io/badge/python-3.9-blue.svg)](https://www.python.org/downloads/release/python-390/) 
[![Flask](https://img.shields.io/badge/Flask-2.0+-green.svg)](https://flask.palletsprojects.com/)
[![OpenCV](https://img.shields.io/badge/OpenCV-4.0+-blue.svg)](https://opencv.org/)

A modern, professional web-based attendance management system using face recognition technology. Features a beautiful, responsive web interface with real-time face detection and recognition capabilities.

## ✨ Features

### 🎨 Modern Web Interface
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile devices
- **Dark Theme**: Professional dark theme with smooth animations
- **Real-time Updates**: Live dashboard with statistics and charts
- **Interactive UI**: Intuitive navigation with smooth transitions

### 📊 Dashboard & Analytics
- **Live Statistics**: Total students, today's attendance, subject count, attendance rate
- **Interactive Charts**: Visual representation of attendance trends
- **Recent Activity**: Real-time activity feed
- **Export Capabilities**: Download attendance reports as CSV

### 👥 Student Management
- **Easy Registration**: Simple form-based student registration
- **Face Capture**: Automated image capture with face detection guide
- **Model Training**: One-click model training for face recognition
- **Student Database**: Organized student information management

### 📷 Face Recognition
- **Real-time Detection**: Live face detection during attendance
- **High Accuracy**: Advanced LBPH face recognition algorithm
- **Visual Feedback**: Real-time recognition status and face bounding boxes
- **Batch Processing**: Efficient handling of multiple students

### 📈 Attendance Tracking
- **Subject-based Organization**: Separate attendance for different subjects
- **Time Stamping**: Automatic date and time recording
- **Duplicate Prevention**: Smart duplicate detection
- **Session Management**: Start/stop attendance sessions

### 📋 Records & Reports
- **Advanced Filtering**: Filter by subject, date range, student
- **Search Functionality**: Quick search through attendance records
- **Data Export**: Export filtered data as CSV files
- **Pagination**: Efficient handling of large datasets

## 🚀 Quick Start

### Prerequisites
- Python 3.7 or higher
- Webcam/Camera access
- Modern web browser (Chrome, Firefox, Safari, Edge)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/Attendance-Management-system-using-face-recognition.git
   cd Attendance-Management-system-using-face-recognition
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the web application**
   ```bash
   python run_web_app.py
   ```
   
   Or alternatively:
   ```bash
   python app.py
   ```

4. **Access the application**
   - Open your web browser
   - Navigate to `http://localhost:5000`
   - The application will automatically open in your default browser

## 📖 User Guide

### 1. Dashboard
- View system statistics and attendance overview
- Monitor recent activity and trends
- Access quick navigation to all features

### 2. Register New Student
1. Click "Register Student" in the navigation
2. Fill in the student details (Enrollment Number, Name, Subject)
3. Click "Start Camera" to begin face capture
4. Position face within the guide circle
5. Click "Capture Images" to take 50 training images
6. Click "Train Model" to train the recognition model
7. Click "Register Student" to complete registration

### 3. Take Attendance
1. Navigate to "Take Attendance"
2. Select the subject from the dropdown
3. Click "Start Attendance" to begin the session
4. Students position themselves in front of the camera
5. System automatically recognizes and marks attendance
6. Click "Stop Attendance" to end the session

### 4. View Records
1. Go to "View Records" section
2. Use filters to narrow down results:
   - Select specific subject
   - Choose date range
   - Search by student name
3. Click "Load Records" to fetch data
4. Use "Export CSV" to download filtered data

## 🛠️ Technical Details

### Architecture
- **Frontend**: HTML5, CSS3, JavaScript (ES6+)
- **Backend**: Flask (Python)
- **Face Recognition**: OpenCV with LBPH algorithm
- **Database**: CSV files for data storage
- **Real-time Communication**: WebRTC for camera access

### File Structure
```
├── app.py                          # Main Flask application
├── run_web_app.py                  # Application launcher
├── requirements.txt                # Python dependencies
├── templates/
│   └── index.html                  # Main web interface
├── static/
│   ├── css/
│   │   └── style.css              # Professional styling
│   └── js/
│       └── app.js                 # Frontend functionality
├── TrainingImage/                  # Student face images
├── TrainingImageLabel/             # Trained model files
├── StudentDetails/                 # Student database
├── Attendance/                     # Attendance records
└── haarcascade_frontalface_default.xml  # Face detection model
```

### API Endpoints
- `GET /` - Main web interface
- `GET /api/dashboard` - Dashboard statistics
- `GET /api/subjects` - List of subjects
- `POST /api/capture-image` - Capture student images
- `POST /api/train-model` - Train recognition model
- `POST /api/register-student` - Register new student
- `POST /api/recognize-face` - Face recognition
- `POST /api/save-attendance` - Save attendance data
- `GET /api/records` - Get attendance records
- `GET /api/export` - Export data as CSV

## 🔧 Configuration

### Camera Settings
The system automatically detects and uses the default camera. For best results:
- Ensure good lighting conditions
- Position face directly in front of camera
- Maintain 1-2 feet distance from camera
- Keep face centered in the detection area

### Model Training
- The system captures 50 images per student for training
- Training typically takes 10-30 seconds depending on system performance
- Higher number of training images improves recognition accuracy

## 🎯 Best Practices

### For Administrators
1. **Regular Model Updates**: Retrain models when adding new students
2. **Data Backup**: Regularly backup attendance and student data
3. **System Maintenance**: Monitor system performance and storage
4. **User Training**: Provide training to staff on system usage

### For Students
1. **Consistent Positioning**: Maintain similar face position during registration and attendance
2. **Good Lighting**: Ensure adequate lighting for face recognition
3. **Clear Face**: Remove glasses, hats, or other face obstructions
4. **Single Person**: Ensure only one person is in camera view

## 🐛 Troubleshooting

### Common Issues

**Camera not working:**
- Check camera permissions in browser
- Ensure no other applications are using the camera
- Try refreshing the page

**Face not recognized:**
- Ensure good lighting conditions
- Retrain the model with better quality images
- Check if student is properly registered

**Slow performance:**
- Close unnecessary browser tabs
- Ensure adequate system resources
- Check internet connection for web-based features

**Export not working:**
- Check browser download settings
- Ensure sufficient disk space
- Try different browser if issues persist

## 🔒 Security & Privacy

- All face data is stored locally on your system
- No data is transmitted to external servers
- Student information is encrypted in CSV files
- Camera access is only used for face recognition
- All data remains under your control

## 🤝 Contributing

We welcome contributions! Please feel free to submit issues, feature requests, or pull requests.

### Development Setup
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- OpenCV community for face recognition algorithms
- Flask team for the excellent web framework
- Contributors and users who provided feedback

## 📞 Support

For support, please:
1. Check the troubleshooting section
2. Search existing issues on GitHub
3. Create a new issue with detailed description
4. Include system information and error messages

---

**Made with ❤️ for educational institutions worldwide**