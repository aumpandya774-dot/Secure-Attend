-- Supabase Database Schema for Class Vision Attendance Management System
-- Run this SQL in your Supabase SQL Editor

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create students table
CREATE TABLE IF NOT EXISTS students (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    enrollment_number VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    phone VARCHAR(20),
    subject VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create subjects table
CREATE TABLE IF NOT EXISTS subjects (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    name VARCHAR(100) UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create attendance_records table
CREATE TABLE IF NOT EXISTS attendance_records (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    student_id UUID REFERENCES students(id) ON DELETE CASCADE,
    subject_id UUID REFERENCES subjects(id) ON DELETE CASCADE,
    attendance_date DATE NOT NULL,
    attendance_time TIME NOT NULL,
    status VARCHAR(20) DEFAULT 'present' CHECK (status IN ('present', 'absent', 'late')),
    confidence_score DECIMAL(5,2),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create attendance_sessions table
CREATE TABLE IF NOT EXISTS attendance_sessions (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    subject_id UUID REFERENCES subjects(id) ON DELETE CASCADE,
    session_date DATE NOT NULL,
    start_time TIMESTAMP WITH TIME ZONE NOT NULL,
    end_time TIMESTAMP WITH TIME ZONE,
    total_students INTEGER DEFAULT 0,
    present_students INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'active' CHECK (status IN ('active', 'completed', 'cancelled')),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create student_images table for face recognition
CREATE TABLE IF NOT EXISTS student_images (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    student_id UUID REFERENCES students(id) ON DELETE CASCADE,
    image_path VARCHAR(500) NOT NULL,
    image_data BYTEA,
    is_training_image BOOLEAN DEFAULT true,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create system_settings table
CREATE TABLE IF NOT EXISTS system_settings (
    id UUID DEFAULT uuid_generate_v4() PRIMARY KEY,
    setting_key VARCHAR(100) UNIQUE NOT NULL,
    setting_value TEXT,
    description TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_students_enrollment ON students(enrollment_number);
CREATE INDEX IF NOT EXISTS idx_attendance_records_student_date ON attendance_records(student_id, attendance_date);
CREATE INDEX IF NOT EXISTS idx_attendance_records_subject_date ON attendance_records(subject_id, attendance_date);
CREATE INDEX IF NOT EXISTS idx_attendance_sessions_subject_date ON attendance_sessions(subject_id, session_date);
CREATE INDEX IF NOT EXISTS idx_student_images_student ON student_images(student_id);

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for updated_at
CREATE TRIGGER update_students_updated_at BEFORE UPDATE ON students
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_subjects_updated_at BEFORE UPDATE ON subjects
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_attendance_records_updated_at BEFORE UPDATE ON attendance_records
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_attendance_sessions_updated_at BEFORE UPDATE ON attendance_sessions
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_system_settings_updated_at BEFORE UPDATE ON system_settings
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert default subjects
INSERT INTO subjects (name, description) VALUES 
('Mathematics', 'Mathematics subject'),
('Physics', 'Physics subject'),
('Chemistry', 'Chemistry subject'),
('Computer Science', 'Computer Science subject'),
('English', 'English subject')
ON CONFLICT (name) DO NOTHING;

-- Insert default system settings
INSERT INTO system_settings (setting_key, setting_value, description) VALUES 
('face_recognition_threshold', '70', 'Confidence threshold for face recognition'),
('max_training_images', '50', 'Maximum number of training images per student'),
('attendance_session_timeout', '20', 'Attendance session timeout in seconds'),
('system_name', 'Class Vision', 'Name of the attendance management system')
ON CONFLICT (setting_key) DO NOTHING;

-- Create views for easier data access
CREATE OR REPLACE VIEW attendance_summary AS
SELECT 
    s.enrollment_number,
    s.name as student_name,
    sub.name as subject_name,
    ar.attendance_date,
    ar.attendance_time,
    ar.status,
    ar.confidence_score
FROM attendance_records ar
JOIN students s ON ar.student_id = s.id
JOIN subjects sub ON ar.subject_id = sub.id
ORDER BY ar.attendance_date DESC, ar.attendance_time DESC;

-- Create view for daily attendance statistics
CREATE OR REPLACE VIEW daily_attendance_stats AS
SELECT 
    ar.attendance_date,
    sub.name as subject_name,
    COUNT(*) as total_records,
    COUNT(CASE WHEN ar.status = 'present' THEN 1 END) as present_count,
    COUNT(CASE WHEN ar.status = 'absent' THEN 1 END) as absent_count,
    COUNT(CASE WHEN ar.status = 'late' THEN 1 END) as late_count,
    ROUND(
        (COUNT(CASE WHEN ar.status = 'present' THEN 1 END)::DECIMAL / COUNT(*)) * 100, 2
    ) as attendance_percentage
FROM attendance_records ar
JOIN subjects sub ON ar.subject_id = sub.id
GROUP BY ar.attendance_date, sub.name
ORDER BY ar.attendance_date DESC;

-- Enable Row Level Security (RLS) for better security
ALTER TABLE students ENABLE ROW LEVEL SECURITY;
ALTER TABLE subjects ENABLE ROW LEVEL SECURITY;
ALTER TABLE attendance_records ENABLE ROW LEVEL SECURITY;
ALTER TABLE attendance_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE student_images ENABLE ROW LEVEL SECURITY;
ALTER TABLE system_settings ENABLE ROW LEVEL SECURITY;

-- Create policies for public access (adjust based on your security needs)
CREATE POLICY "Enable read access for all users" ON students FOR SELECT USING (true);
CREATE POLICY "Enable insert access for all users" ON students FOR INSERT WITH CHECK (true);
CREATE POLICY "Enable update access for all users" ON students FOR UPDATE USING (true);
CREATE POLICY "Enable delete access for all users" ON students FOR DELETE USING (true);

CREATE POLICY "Enable read access for all users" ON subjects FOR SELECT USING (true);
CREATE POLICY "Enable insert access for all users" ON subjects FOR INSERT WITH CHECK (true);
CREATE POLICY "Enable update access for all users" ON subjects FOR UPDATE USING (true);
CREATE POLICY "Enable delete access for all users" ON subjects FOR DELETE USING (true);

CREATE POLICY "Enable read access for all users" ON attendance_records FOR SELECT USING (true);
CREATE POLICY "Enable insert access for all users" ON attendance_records FOR INSERT WITH CHECK (true);
CREATE POLICY "Enable update access for all users" ON attendance_records FOR UPDATE USING (true);
CREATE POLICY "Enable delete access for all users" ON attendance_records FOR DELETE USING (true);

CREATE POLICY "Enable read access for all users" ON attendance_sessions FOR SELECT USING (true);
CREATE POLICY "Enable insert access for all users" ON attendance_sessions FOR INSERT WITH CHECK (true);
CREATE POLICY "Enable update access for all users" ON attendance_sessions FOR UPDATE USING (true);
CREATE POLICY "Enable delete access for all users" ON attendance_sessions FOR DELETE USING (true);

CREATE POLICY "Enable read access for all users" ON student_images FOR SELECT USING (true);
CREATE POLICY "Enable insert access for all users" ON student_images FOR INSERT WITH CHECK (true);
CREATE POLICY "Enable update access for all users" ON student_images FOR UPDATE USING (true);
CREATE POLICY "Enable delete access for all users" ON student_images FOR DELETE USING (true);

CREATE POLICY "Enable read access for all users" ON system_settings FOR SELECT USING (true);
CREATE POLICY "Enable insert access for all users" ON system_settings FOR INSERT WITH CHECK (true);
CREATE POLICY "Enable update access for all users" ON system_settings FOR UPDATE USING (true);
CREATE POLICY "Enable delete access for all users" ON system_settings FOR DELETE USING (true);
