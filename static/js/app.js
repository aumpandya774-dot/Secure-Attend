// Class Vision - Attendance Management System
// Main JavaScript Application

class AttendanceApp {
    constructor() {
        this.currentSection = 'dashboard';
        this.cameraStream = null;
        this.faceDetection = null;
        this.attendanceData = [];
        this.students = [];
        this.subjects = [];
        this.attendanceChart = null;
        this.chartUpdateTimeout = null;
        
        this.init();
    }

    init() {
        this.setupEventListeners();
        this.loadDashboardData();
        this.loadSubjects();
        this.setupChart();
        this.setupMobileMenu();
        this.setupChartResizeHandler();
    }

    // Event Listeners
    setupEventListeners() {
        // Navigation
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', (e) => {
                e.preventDefault();
                const section = link.dataset.section;
                this.navigateToSection(section);
            });
        });

        // Register Student Form
        document.getElementById('register-form').addEventListener('submit', (e) => {
            e.preventDefault();
            this.handleStudentRegistration();
        });

        document.getElementById('start-camera-btn').addEventListener('click', () => {
            this.startCamera('camera-feed');
        });

        document.getElementById('capture-btn').addEventListener('click', () => {
            this.startImageCapture();
        });

        document.getElementById('train-btn').addEventListener('click', () => {
            this.trainModel();
        });

        // Attendance
        document.getElementById('start-attendance-btn').addEventListener('click', () => {
            this.startAttendance();
        });

        document.getElementById('stop-attendance-btn').addEventListener('click', () => {
            this.stopAttendance();
        });

        // Records
        document.getElementById('load-records-btn').addEventListener('click', () => {
            this.loadAttendanceRecords();
        });

        document.getElementById('export-btn').addEventListener('click', () => {
            this.exportRecords();
        });

        // Search
        document.getElementById('search-records').addEventListener('input', (e) => {
            this.filterRecords(e.target.value);
        });
    }

    // Navigation
    navigateToSection(section) {
        // Update active nav link
        document.querySelectorAll('.nav-link').forEach(link => {
            link.classList.remove('active');
        });
        document.querySelector(`[data-section="${section}"]`).classList.add('active');

        // Update active section
        document.querySelectorAll('.section').forEach(sec => {
            sec.classList.remove('active');
        });
        document.getElementById(section).classList.add('active');

        this.currentSection = section;

        // Load section-specific data
        switch (section) {
            case 'dashboard':
                this.loadDashboardData();
                break;
            case 'register':
                this.loadSubjects();
                break;
            case 'attendance':
                this.loadSubjects('attendance-subject');
                break;
            case 'view':
                this.loadSubjects('record-subject');
                this.loadAttendanceRecords();
                break;
        }
    }

    // Mobile Menu
    setupMobileMenu() {
        const navToggle = document.querySelector('.nav-toggle');
        const navMenu = document.querySelector('.nav-menu');

        navToggle.addEventListener('click', () => {
            navToggle.classList.toggle('active');
            navMenu.classList.toggle('active');
        });

        // Close menu when clicking on a link
        document.querySelectorAll('.nav-link').forEach(link => {
            link.addEventListener('click', () => {
                navToggle.classList.remove('active');
                navMenu.classList.remove('active');
            });
        });
    }

    // Dashboard
    async loadDashboardData() {
        try {
            this.showLoading('Loading dashboard data...');
            
            const response = await fetch('/api/dashboard');
            const data = await response.json();
            
            if (data.error) {
                throw new Error(data.error);
            }
            
            // Update stats
            document.getElementById('total-students').textContent = data.totalStudents || 0;
            document.getElementById('today-attendance').textContent = data.todayAttendance || 0;
            document.getElementById('total-subjects').textContent = data.totalSubjects || 0;
            document.getElementById('attendance-rate').textContent = `${data.attendanceRate || 0}%`;
            
            // Update chart with debounce
            this.debouncedUpdateChart(data.chartData);
            
            // Update activity list
            this.updateActivityList(data.recentActivity);
            
        } catch (error) {
            this.showToast('Error loading dashboard data: ' + error.message, 'error');
            console.error('Dashboard error:', error);
            
            // Show fallback data
            document.getElementById('total-students').textContent = '0';
            document.getElementById('today-attendance').textContent = '0';
            document.getElementById('total-subjects').textContent = '0';
            document.getElementById('attendance-rate').textContent = '0%';
        } finally {
            this.hideLoading();
        }
    }

    debouncedUpdateChart(data) {
        // Clear existing timeout
        if (this.chartUpdateTimeout) {
            clearTimeout(this.chartUpdateTimeout);
        }
        
        // Set new timeout
        this.chartUpdateTimeout = setTimeout(() => {
            this.updateChart(data);
        }, 300); // 300ms debounce
    }

    updateChart(data) {
        try {
            const ctx = document.getElementById('attendanceChart');
            if (!ctx) {
                console.error('Chart canvas not found');
                return;
            }
            
            const chartContext = ctx.getContext('2d');
            
            // Destroy existing chart if it exists
            if (this.attendanceChart) {
                this.attendanceChart.destroy();
                this.attendanceChart = null;
            }
            
            // Ensure data is valid and clean
            const chartData = data || {};
            let labels = chartData.labels || ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'];
            let values = chartData.values || [0, 0, 0, 0, 0, 0, 0];
            
            // Clean and validate data
            labels = labels.map(label => String(label).substring(0, 3)); // Ensure max 3 chars for day abbreviations
            values = values.map(value => {
                const num = parseFloat(value);
                return isNaN(num) ? 0 : Math.max(0, Math.min(100, num)); // Clamp between 0-100
            });
            
            // Validate data arrays have same length
            const minLength = Math.min(labels.length, values.length);
            const validLabels = labels.slice(0, minLength);
            const validValues = values.slice(0, minLength);
            
            // Ensure we have at least some data
            if (validLabels.length === 0) {
                validLabels.push('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun');
                validValues.push(0, 0, 0, 0, 0, 0, 0);
            }
            
            this.attendanceChart = new Chart(chartContext, {
                type: 'line',
                data: {
                    labels: validLabels,
                    datasets: [{
                        label: 'Attendance Rate (%)',
                        data: validValues,
                        borderColor: '#6366f1',
                        backgroundColor: 'rgba(99, 102, 241, 0.1)',
                        borderWidth: 3,
                        fill: true,
                        tension: 0.4,
                        pointBackgroundColor: '#6366f1',
                        pointBorderColor: '#ffffff',
                        pointBorderWidth: 2,
                        pointRadius: 5,
                        pointHoverRadius: 7
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 1000,
                        easing: 'easeInOutQuart'
                    },
                    plugins: {
                        legend: {
                            labels: {
                                color: '#f8fafc',
                                font: {
                                    size: 12
                                }
                            }
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.8)',
                            titleColor: '#f8fafc',
                            bodyColor: '#f8fafc',
                            borderColor: '#6366f1',
                            borderWidth: 1
                        }
                    },
                    scales: {
                        x: {
                            ticks: {
                                color: '#cbd5e1',
                                font: {
                                    size: 11
                                }
                            },
                            grid: {
                                color: '#334155',
                                drawBorder: false
                            }
                        },
                        y: {
                            beginAtZero: true,
                            max: 100,
                            ticks: {
                                color: '#cbd5e1',
                                font: {
                                    size: 11
                                },
                                callback: function(value) {
                                    return value + '%';
                                }
                            },
                            grid: {
                                color: '#334155',
                                drawBorder: false
                            }
                        }
                    },
                    interaction: {
                        intersect: false,
                        mode: 'index'
                    }
                }
            });
        } catch (error) {
            console.error('Error updating chart:', error);
            this.showToast('Error loading chart data', 'error');
        }
    }

    setupChartResizeHandler() {
        // Handle window resize to prevent chart glitching
        let resizeTimeout;
        window.addEventListener('resize', () => {
            clearTimeout(resizeTimeout);
            resizeTimeout = setTimeout(() => {
                if (this.attendanceChart) {
                    this.attendanceChart.resize();
                }
            }, 250);
        });
    }

    updateActivityList(activities) {
        const container = document.getElementById('activity-list');
        container.innerHTML = '';
        
        const defaultActivities = [
            { icon: 'fas fa-user-plus', title: 'New student registered', time: '2 hours ago' },
            { icon: 'fas fa-camera', title: 'Attendance taken for Mathematics', time: '3 hours ago' },
            { icon: 'fas fa-chart-bar', title: 'Weekly report generated', time: '1 day ago' },
            { icon: 'fas fa-download', title: 'Attendance data exported', time: '2 days ago' }
        ];
        
        const activityData = activities || defaultActivities;
        
        activityData.forEach(activity => {
            const item = document.createElement('div');
            item.className = 'activity-item';
            item.innerHTML = `
                <div class="activity-icon">
                    <i class="${activity.icon}"></i>
                </div>
                <div class="activity-content">
                    <div class="activity-title">${activity.title}</div>
                    <div class="activity-time">${activity.time}</div>
                </div>
            `;
            container.appendChild(item);
        });
    }

    // Camera and Face Recognition
    async startCamera(videoId) {
        try {
            this.showLoading('Starting camera...');
            
            const video = document.getElementById(videoId);
            const stream = await navigator.mediaDevices.getUserMedia({ 
                video: { 
                    width: { ideal: 640 },
                    height: { ideal: 480 }
                } 
            });
            
            video.srcObject = stream;
            this.cameraStream = stream;
            
            // Enable capture button
            document.getElementById('capture-btn').disabled = false;
            document.getElementById('start-camera-btn').textContent = 'Camera Active';
            document.getElementById('start-camera-btn').disabled = true;
            
            this.showToast('Camera started successfully', 'success');
            
        } catch (error) {
            this.showToast('Error accessing camera: ' + error.message, 'error');
            console.error('Camera error:', error);
        } finally {
            this.hideLoading();
        }
    }

    async startImageCapture() {
        const enrollment = document.getElementById('enrollment').value;
        const studentName = document.getElementById('student-name').value;
        
        if (!enrollment || !studentName) {
            this.showToast('Please enter enrollment number and student name', 'warning');
            return;
        }
        
        if (!this.cameraStream) {
            this.showToast('Please start camera first', 'warning');
            return;
        }
        
        try {
            this.showLoading('Capturing images...');
            
            const video = document.getElementById('camera-feed');
            const canvas = document.getElementById('capture-canvas');
            const progressBar = document.getElementById('capture-progress');
            const progressText = document.getElementById('progress-text');
            
            let capturedImages = 0;
            const totalImages = 50;
            
            const captureInterval = setInterval(async () => {
                if (capturedImages >= totalImages) {
                    clearInterval(captureInterval);
                    this.showToast('Image capture completed', 'success');
                    document.getElementById('train-btn').disabled = false;
                    progressText.textContent = 'Ready to train model';
                    this.hideLoading();
                    return;
                }
                
                // Capture frame
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                const ctx = canvas.getContext('2d');
                ctx.drawImage(video, 0, 0);
                
                // Convert to blob and send to server
                canvas.toBlob(async (blob) => {
                    const formData = new FormData();
                    formData.append('image', blob);
                    formData.append('enrollment', enrollment);
                    formData.append('name', studentName);
                    formData.append('imageNumber', capturedImages + 1);
                    
                    try {
                        await fetch('/api/capture-image', {
                            method: 'POST',
                            body: formData
                        });
                    } catch (error) {
                        console.error('Error saving image:', error);
                    }
                }, 'image/jpeg', 0.8);
                
                capturedImages++;
                const progress = (capturedImages / totalImages) * 100;
                progressBar.style.width = `${progress}%`;
                progressText.textContent = `Captured ${capturedImages}/${totalImages} images`;
                
            }, 200); // Capture every 200ms
            
        } catch (error) {
            this.showToast('Error capturing images: ' + error.message, 'error');
            console.error('Capture error:', error);
        }
    }

    async trainModel() {
        try {
            this.showLoading('Training model...');
            
            const response = await fetch('/api/train-model', {
                method: 'POST'
            });
            
            if (response.ok) {
                this.showToast('Model trained successfully', 'success');
                document.getElementById('register-btn').disabled = false;
            } else {
                throw new Error('Training failed');
            }
            
        } catch (error) {
            this.showToast('Error training model: ' + error.message, 'error');
            console.error('Training error:', error);
        } finally {
            this.hideLoading();
        }
    }

    async handleStudentRegistration() {
        const enrollment = document.getElementById('enrollment').value;
        const studentName = document.getElementById('student-name').value;
        const subject = document.getElementById('subject').value;
        
        try {
            this.showLoading('Registering student...');
            
            const response = await fetch('/api/register-student', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    enrollment,
                    name: studentName,
                    subject
                })
            });
            
            if (response.ok) {
                this.showToast('Student registered successfully', 'success');
                this.resetRegistrationForm();
                this.loadDashboardData();
            } else {
                throw new Error('Registration failed');
            }
            
        } catch (error) {
            this.showToast('Error registering student: ' + error.message, 'error');
            console.error('Registration error:', error);
        } finally {
            this.hideLoading();
        }
    }

    resetRegistrationForm() {
        document.getElementById('register-form').reset();
        document.getElementById('capture-btn').disabled = true;
        document.getElementById('train-btn').disabled = true;
        document.getElementById('register-btn').disabled = true;
        document.getElementById('start-camera-btn').disabled = false;
        document.getElementById('start-camera-btn').textContent = 'Start Camera';
        document.getElementById('capture-progress').style.width = '0%';
        document.getElementById('progress-text').textContent = 'Ready to capture';
        
        if (this.cameraStream) {
            this.cameraStream.getTracks().forEach(track => track.stop());
            this.cameraStream = null;
        }
    }

    // Attendance
    async startAttendance() {
        const subject = document.getElementById('attendance-subject').value;
        
        if (!subject) {
            this.showToast('Please select a subject', 'warning');
            return;
        }
        
        try {
            this.showLoading('Starting attendance...');
            
            await this.startCamera('attendance-camera-feed');
            
            // Start face recognition
            this.startFaceRecognition(subject);
            
            document.getElementById('start-attendance-btn').disabled = true;
            document.getElementById('stop-attendance-btn').disabled = false;
            
            this.showToast('Attendance session started', 'success');
            
        } catch (error) {
            this.showToast('Error starting attendance: ' + error.message, 'error');
            console.error('Attendance error:', error);
        } finally {
            this.hideLoading();
        }
    }

    async startFaceRecognition(subject) {
        const video = document.getElementById('attendance-camera-feed');
        const statusElement = document.getElementById('attendance-status');
        const recognitionBox = document.getElementById('recognition-box');
        
        const recognitionInterval = setInterval(async () => {
            if (!this.cameraStream) {
                clearInterval(recognitionInterval);
                return;
            }
            
            try {
                // Capture frame for recognition
                const canvas = document.createElement('canvas');
                canvas.width = video.videoWidth;
                canvas.height = video.videoHeight;
                const ctx = canvas.getContext('2d');
                ctx.drawImage(video, 0, 0);
                
                // Send to server for face recognition
                canvas.toBlob(async (blob) => {
                    const formData = new FormData();
                    formData.append('image', blob);
                    formData.append('subject', subject);
                    
                    try {
                        const response = await fetch('/api/recognize-face', {
                            method: 'POST',
                            body: formData
                        });
                        
                        if (response.ok) {
                            const result = await response.json();
                            
                            if (result.recognized && result.student) {
                                this.handleRecognizedStudent(result.student, subject);
                                
                                // Show recognition box
                                recognitionBox.style.display = 'block';
                                recognitionBox.style.left = result.faceBox.x + 'px';
                                recognitionBox.style.top = result.faceBox.y + 'px';
                                recognitionBox.style.width = result.faceBox.width + 'px';
                                recognitionBox.style.height = result.faceBox.height + 'px';
                                
                                statusElement.innerHTML = `
                                    <i class="fas fa-check-circle" style="color: #10b981;"></i>
                                    <span>Recognized: ${result.student.name}</span>
                                `;
                                
                                setTimeout(() => {
                                    recognitionBox.style.display = 'none';
                                }, 2000);
                            } else {
                                statusElement.innerHTML = `
                                    <i class="fas fa-search"></i>
                                    <span>Looking for faces...</span>
                                `;
                                recognitionBox.style.display = 'none';
                            }
                        }
                    } catch (error) {
                        console.error('Recognition error:', error);
                    }
                }, 'image/jpeg', 0.8);
                
            } catch (error) {
                console.error('Face recognition error:', error);
            }
        }, 1000); // Check every second
        
        this.faceDetection = recognitionInterval;
    }

    handleRecognizedStudent(student, subject) {
        // Check if already marked
        const existingIndex = this.attendanceData.findIndex(
            item => item.enrollment === student.enrollment && item.subject === subject
        );
        
        if (existingIndex === -1) {
            // Add to attendance data
            const attendanceRecord = {
                ...student,
                subject,
                timestamp: new Date().toISOString(),
                time: new Date().toLocaleTimeString()
            };
            
            this.attendanceData.push(attendanceRecord);
            this.updateAttendanceList();
            this.showToast(`${student.name} marked present`, 'success');
        }
    }

    updateAttendanceList() {
        const container = document.getElementById('attendance-items');
        container.innerHTML = '';
        
        this.attendanceData.forEach(record => {
            const item = document.createElement('div');
            item.className = 'attendance-item';
            item.innerHTML = `
                <div class="student-info">
                    <div class="student-name">${record.name}</div>
                    <div class="student-id">${record.enrollment}</div>
                </div>
                <div class="time">${record.time}</div>
            `;
            container.appendChild(item);
        });
    }

    async stopAttendance() {
        try {
            this.showLoading('Stopping attendance...');
            
            // Stop camera
            if (this.cameraStream) {
                this.cameraStream.getTracks().forEach(track => track.stop());
                this.cameraStream = null;
            }
            
            // Stop face recognition
            if (this.faceDetection) {
                clearInterval(this.faceDetection);
                this.faceDetection = null;
            }
            
            // Save attendance data
            if (this.attendanceData.length > 0) {
                const subject = document.getElementById('attendance-subject').value;
                await this.saveAttendanceData(subject);
            }
            
            document.getElementById('start-attendance-btn').disabled = false;
            document.getElementById('stop-attendance-btn').disabled = true;
            
            this.showToast('Attendance session ended', 'success');
            
        } catch (error) {
            this.showToast('Error stopping attendance: ' + error.message, 'error');
            console.error('Stop attendance error:', error);
        } finally {
            this.hideLoading();
        }
    }

    async saveAttendanceData(subject) {
        try {
            const response = await fetch('/api/save-attendance', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    subject,
                    attendance: this.attendanceData
                })
            });
            
            if (response.ok) {
                this.attendanceData = [];
                this.updateAttendanceList();
                this.loadDashboardData();
            }
            
        } catch (error) {
            console.error('Save attendance error:', error);
        }
    }

    // Records
    async loadSubjects(selectId = 'subject') {
        try {
            const response = await fetch('/api/subjects');
            const subjects = await response.json();
            
            const select = document.getElementById(selectId);
            if (select) {
                select.innerHTML = '<option value="">Select Subject</option>';
                subjects.forEach(subject => {
                    const option = document.createElement('option');
                    option.value = subject;
                    option.textContent = subject;
                    select.appendChild(option);
                });
            }
            
        } catch (error) {
            console.error('Error loading subjects:', error);
        }
    }

    async loadAttendanceRecords() {
        try {
            this.showLoading('Loading records...');
            
            const subject = document.getElementById('record-subject').value;
            const startDate = document.getElementById('start-date').value;
            const endDate = document.getElementById('end-date').value;
            
            const params = new URLSearchParams();
            if (subject) params.append('subject', subject);
            if (startDate) params.append('start_date', startDate);
            if (endDate) params.append('end_date', endDate);
            
            const response = await fetch(`/api/records?${params}`);
            const records = await response.json();
            
            this.displayRecords(records);
            
        } catch (error) {
            this.showToast('Error loading records: ' + error.message, 'error');
            console.error('Records error:', error);
        } finally {
            this.hideLoading();
        }
    }

    displayRecords(records) {
        const tbody = document.getElementById('records-tbody');
        tbody.innerHTML = '';
        
        if (records.length === 0) {
            tbody.innerHTML = `
                <tr>
                    <td colspan="6" style="text-align: center; color: var(--text-muted);">
                        No records found
                    </td>
                </tr>
            `;
            return;
        }
        
        records.forEach(record => {
            const row = document.createElement('tr');
            row.innerHTML = `
                <td>${record.enrollment}</td>
                <td>${record.name}</td>
                <td>${record.subject}</td>
                <td>${new Date(record.date).toLocaleDateString()}</td>
                <td>${record.time}</td>
                <td><span class="status-badge status-present">Present</span></td>
            `;
            tbody.appendChild(row);
        });
    }

    filterRecords(searchTerm) {
        const rows = document.querySelectorAll('#records-tbody tr');
        
        rows.forEach(row => {
            const text = row.textContent.toLowerCase();
            const matches = text.includes(searchTerm.toLowerCase());
            row.style.display = matches ? '' : 'none';
        });
    }

    async exportRecords() {
        try {
            this.showLoading('Exporting records...');
            
            const subject = document.getElementById('record-subject').value;
            const startDate = document.getElementById('start-date').value;
            const endDate = document.getElementById('end-date').value;
            
            const params = new URLSearchParams();
            if (subject) params.append('subject', subject);
            if (startDate) params.append('start_date', startDate);
            if (endDate) params.append('end_date', endDate);
            
            const response = await fetch(`/api/export?${params}`);
            const blob = await response.blob();
            
            // Download file
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `attendance_${new Date().toISOString().split('T')[0]}.csv`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);
            
            this.showToast('Records exported successfully', 'success');
            
        } catch (error) {
            this.showToast('Error exporting records: ' + error.message, 'error');
            console.error('Export error:', error);
        } finally {
            this.hideLoading();
        }
    }

    // Utility Functions
    showLoading(message = 'Loading...') {
        const overlay = document.getElementById('loading-overlay');
        const text = document.getElementById('loading-text');
        text.textContent = message;
        overlay.classList.add('active');
    }

    hideLoading() {
        const overlay = document.getElementById('loading-overlay');
        overlay.classList.remove('active');
    }

    showToast(message, type = 'info', title = '') {
        const container = document.getElementById('toast-container');
        
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        
        const icons = {
            success: 'fas fa-check-circle',
            error: 'fas fa-exclamation-circle',
            warning: 'fas fa-exclamation-triangle',
            info: 'fas fa-info-circle'
        };
        
        toast.innerHTML = `
            <i class="toast-icon ${icons[type] || icons.info}"></i>
            <div class="toast-content">
                ${title ? `<div class="toast-title">${title}</div>` : ''}
                <div class="toast-message">${message}</div>
            </div>
            <button class="toast-close" onclick="this.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        `;
        
        container.appendChild(toast);
        
        // Auto remove after 5 seconds
        setTimeout(() => {
            if (toast.parentElement) {
                toast.remove();
            }
        }, 5000);
    }
}

// Initialize the application when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.app = new AttendanceApp();
});

// Handle page visibility changes
document.addEventListener('visibilitychange', () => {
    if (document.hidden && window.app.cameraStream) {
        // Pause camera when page is hidden
        window.app.cameraStream.getTracks().forEach(track => {
            track.enabled = false;
        });
    } else if (!document.hidden && window.app.cameraStream) {
        // Resume camera when page is visible
        window.app.cameraStream.getTracks().forEach(track => {
            track.enabled = true;
        });
    }
});

// Handle window beforeunload
window.addEventListener('beforeunload', () => {
    if (window.app.cameraStream) {
        window.app.cameraStream.getTracks().forEach(track => track.stop());
    }
});
