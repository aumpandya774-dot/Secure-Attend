"""
Database models and operations for Supabase integration
"""

from supabase import create_client, Client
from typing import List, Dict, Optional, Any
import json
import base64
from datetime import datetime, date, time, timedelta
from config import Config

class SupabaseService:
    """Service class for Supabase operations"""
    
    def __init__(self):
        self.supabase: Client = create_client(
            Config.SUPABASE_URL,
            Config.SUPABASE_KEY
        )
    
    # Student operations
    def create_student(self, enrollment_number: str, name: str, email: str = None, 
                      phone: str = None, subject: str = None) -> Dict[str, Any]:
        """Create a new student"""
        try:
            data = {
                'enrollment_number': enrollment_number,
                'name': name,
                'email': email,
                'phone': phone,
                'subject': subject
            }
            result = self.supabase.table('students').insert(data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error creating student: {e}")
            return None
    
    def get_student_by_enrollment(self, enrollment_number: str) -> Optional[Dict[str, Any]]:
        """Get student by enrollment number"""
        try:
            result = self.supabase.table('students').select('*').eq('enrollment_number', enrollment_number).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error getting student: {e}")
            return None
    
    def get_all_students(self) -> List[Dict[str, Any]]:
        """Get all students"""
        try:
            result = self.supabase.table('students').select('*').order('created_at', desc=True).execute()
            return result.data
        except Exception as e:
            print(f"Error getting students: {e}")
            return []
    
    def update_student(self, student_id: str, **kwargs) -> Optional[Dict[str, Any]]:
        """Update student information"""
        try:
            result = self.supabase.table('students').update(kwargs).eq('id', student_id).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error updating student: {e}")
            return None
    
    def delete_student(self, student_id: str) -> bool:
        """Delete a student"""
        try:
            result = self.supabase.table('students').delete().eq('id', student_id).execute()
            return True
        except Exception as e:
            print(f"Error deleting student: {e}")
            return False
    
    # Subject operations
    def create_subject(self, name: str, description: str = None) -> Dict[str, Any]:
        """Create a new subject"""
        try:
            data = {
                'name': name,
                'description': description
            }
            result = self.supabase.table('subjects').insert(data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error creating subject: {e}")
            return None
    
    def get_all_subjects(self) -> List[Dict[str, Any]]:
        """Get all subjects"""
        try:
            result = self.supabase.table('subjects').select('*').order('name').execute()
            return result.data
        except Exception as e:
            print(f"Error getting subjects: {e}")
            return []
    
    def get_subject_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Get subject by name"""
        try:
            result = self.supabase.table('subjects').select('*').eq('name', name).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error getting subject: {e}")
            return None
    
    # Attendance operations
    def create_attendance_record(self, student_id: str, subject_id: str, 
                               attendance_date: date, attendance_time: time,
                               status: str = 'present', confidence_score: float = None) -> Dict[str, Any]:
        """Create an attendance record"""
        try:
            data = {
                'student_id': student_id,
                'subject_id': subject_id,
                'attendance_date': attendance_date.isoformat(),
                'attendance_time': attendance_time.isoformat(),
                'status': status,
                'confidence_score': confidence_score
            }
            result = self.supabase.table('attendance_records').insert(data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error creating attendance record: {e}")
            return None
    
    def get_attendance_records(self, subject_id: str = None, student_id: str = None,
                             start_date: date = None, end_date: date = None) -> List[Dict[str, Any]]:
        """Get attendance records with optional filters"""
        try:
            query = self.supabase.table('attendance_records').select('*')
            
            if subject_id:
                query = query.eq('subject_id', subject_id)
            if student_id:
                query = query.eq('student_id', student_id)
            if start_date:
                query = query.gte('attendance_date', start_date.isoformat())
            if end_date:
                query = query.lte('attendance_date', end_date.isoformat())
            
            result = query.order('attendance_date', desc=True).order('attendance_time', desc=True).execute()
            return result.data
        except Exception as e:
            print(f"Error getting attendance records: {e}")
            return []
    
    def get_attendance_summary(self, subject_id: str = None, start_date: date = None, 
                             end_date: date = None) -> List[Dict[str, Any]]:
        """Get attendance summary using the view"""
        try:
            query = self.supabase.table('attendance_summary').select('*')
            
            if subject_id:
                query = query.eq('subject_id', subject_id)
            if start_date:
                query = query.gte('attendance_date', start_date.isoformat())
            if end_date:
                query = query.lte('attendance_date', end_date.isoformat())
            
            result = query.order('attendance_date', desc=True).execute()
            return result.data
        except Exception as e:
            print(f"Error getting attendance summary: {e}")
            return []
    
    def get_daily_attendance_stats(self, start_date: date = None, end_date: date = None) -> List[Dict[str, Any]]:
        """Get daily attendance statistics"""
        try:
            query = self.supabase.table('daily_attendance_stats').select('*')
            
            if start_date:
                query = query.gte('attendance_date', start_date.isoformat())
            if end_date:
                query = query.lte('attendance_date', end_date.isoformat())
            
            result = query.order('attendance_date', desc=True).execute()
            return result.data
        except Exception as e:
            print(f"Error getting daily attendance stats: {e}")
            return []
    
    # Attendance session operations
    def create_attendance_session(self, subject_id: str, session_date: date) -> Dict[str, Any]:
        """Create a new attendance session"""
        try:
            data = {
                'subject_id': subject_id,
                'session_date': session_date.isoformat(),
                'start_time': datetime.now().isoformat(),
                'status': 'active'
            }
            result = self.supabase.table('attendance_sessions').insert(data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error creating attendance session: {e}")
            return None
    
    def end_attendance_session(self, session_id: str, total_students: int, present_students: int) -> bool:
        """End an attendance session"""
        try:
            data = {
                'end_time': datetime.now().isoformat(),
                'total_students': total_students,
                'present_students': present_students,
                'status': 'completed'
            }
            result = self.supabase.table('attendance_sessions').update(data).eq('id', session_id).execute()
            return True
        except Exception as e:
            print(f"Error ending attendance session: {e}")
            return False
    
    # Student image operations
    def save_student_image(self, student_id: str, image_path: str, 
                          image_data: bytes = None, is_training_image: bool = True) -> Dict[str, Any]:
        """Save student image information"""
        try:
            data = {
                'student_id': student_id,
                'image_path': image_path,
                'is_training_image': is_training_image
            }
            
            if image_data:
                # Convert bytes to base64 for storage
                data['image_data'] = base64.b64encode(image_data).decode('utf-8')
            
            result = self.supabase.table('student_images').insert(data).execute()
            return result.data[0] if result.data else None
        except Exception as e:
            print(f"Error saving student image: {e}")
            return None
    
    def get_student_images(self, student_id: str) -> List[Dict[str, Any]]:
        """Get all images for a student"""
        try:
            result = self.supabase.table('student_images').select('*').eq('student_id', student_id).execute()
            return result.data
        except Exception as e:
            print(f"Error getting student images: {e}")
            return []
    
    # System settings operations
    def get_setting(self, key: str) -> Optional[str]:
        """Get a system setting value"""
        try:
            result = self.supabase.table('system_settings').select('setting_value').eq('setting_key', key).execute()
            return result.data[0]['setting_value'] if result.data else None
        except Exception as e:
            print(f"Error getting setting: {e}")
            return None
    
    def set_setting(self, key: str, value: str, description: str = None) -> bool:
        """Set a system setting value"""
        try:
            data = {
                'setting_key': key,
                'setting_value': value,
                'description': description
            }
            result = self.supabase.table('system_settings').upsert(data).execute()
            return True
        except Exception as e:
            print(f"Error setting setting: {e}")
            return False
    
    # Dashboard data operations
    def get_dashboard_stats(self) -> Dict[str, Any]:
        """Get dashboard statistics"""
        try:
            # Get total students
            students_result = self.supabase.table('students').select('id', count='exact').execute()
            total_students = students_result.count or 0
            
            # Get total subjects
            subjects_result = self.supabase.table('subjects').select('id', count='exact').execute()
            total_subjects = subjects_result.count or 0
            
            # Get today's attendance
            today = date.today().isoformat()
            today_attendance_result = self.supabase.table('attendance_records').select('id', count='exact').eq('attendance_date', today).execute()
            today_attendance = today_attendance_result.count or 0
            
            # Calculate attendance rate (last 7 days)
            week_ago = (datetime.now().date() - timedelta(days=7)).isoformat()
            week_stats = self.get_daily_attendance_stats(
                start_date=datetime.strptime(week_ago, '%Y-%m-%d').date(),
                end_date=date.today()
            )
            
            attendance_rate = 0
            if week_stats:
                total_present = sum(stat.get('present_count', 0) for stat in week_stats)
                total_records = sum(stat.get('total_records', 0) for stat in week_stats)
                if total_records > 0:
                    attendance_rate = round((total_present / total_records) * 100, 1)
            
            return {
                'total_students': total_students,
                'total_subjects': total_subjects,
                'today_attendance': today_attendance,
                'attendance_rate': attendance_rate
            }
        except Exception as e:
            print(f"Error getting dashboard stats: {e}")
            return {
                'total_students': 0,
                'total_subjects': 0,
                'today_attendance': 0,
                'attendance_rate': 0
            }
    
    def get_chart_data(self, days: int = 7) -> Dict[str, Any]:
        """Get chart data for the last N days"""
        try:
            start_date = (datetime.now().date() - timedelta(days=days-1)).isoformat()
            end_date = date.today().isoformat()
            
            stats = self.get_daily_attendance_stats(
                start_date=datetime.strptime(start_date, '%Y-%m-%d').date(),
                end_date=date.today()
            )
            
            labels = []
            values = []
            
            # Create a date range
            current_date = datetime.strptime(start_date, '%Y-%m-%d').date()
            end_date_obj = date.today()
            
            while current_date <= end_date_obj:
                date_str = current_date.isoformat()
                # Use day abbreviation for better chart display
                day_abbr = current_date.strftime('%a')  # Mon, Tue, Wed, etc.
                labels.append(day_abbr)
                
                # Find stats for this date
                day_stats = next((stat for stat in stats if stat['attendance_date'] == date_str), None)
                if day_stats:
                    values.append(day_stats.get('attendance_percentage', 0))
                else:
                    values.append(0)
                
                current_date += timedelta(days=1)
            
            return {
                'labels': labels,
                'values': values
            }
        except Exception as e:
            print(f"Error getting chart data: {e}")
            return {
                'labels': ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'],
                'values': [0, 0, 0, 0, 0, 0, 0]
            }
