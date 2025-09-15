#!/usr/bin/env python3
"""
Data Migration Script for Class Vision Attendance Management System
Migrates existing CSV data to Supabase
"""

import os
import pandas as pd
import glob
from datetime import datetime
from database.models import SupabaseService
from config import Config

class DataMigrator:
    def __init__(self):
        self.db_service = SupabaseService()
        self.migrated_students = 0
        self.migrated_attendance = 0
        self.migrated_subjects = 0
    
    def migrate_students(self):
        """Migrate students from CSV to Supabase"""
        print("📚 Migrating students...")
        
        csv_file = Config.STUDENT_DETAIL_PATH
        if not os.path.exists(csv_file):
            print("⚠️  No student CSV file found")
            return
        
        try:
            df = pd.read_csv(csv_file)
            print(f"Found {len(df)} students in CSV")
            
            for _, row in df.iterrows():
                enrollment = str(row.get('Enrollment', ''))
                name = str(row.get('Name', ''))
                
                if enrollment and name:
                    # Check if student already exists
                    existing = self.db_service.get_student_by_enrollment(enrollment)
                    if not existing:
                        student = self.db_service.create_student(enrollment, name)
                        if student:
                            self.migrated_students += 1
                            print(f"✅ Migrated student: {name} ({enrollment})")
                        else:
                            print(f"❌ Failed to migrate: {name} ({enrollment})")
                    else:
                        print(f"⏭️  Student already exists: {name} ({enrollment})")
            
            print(f"✅ Migrated {self.migrated_students} students")
            
        except Exception as e:
            print(f"❌ Error migrating students: {e}")
    
    def migrate_subjects(self):
        """Migrate subjects from attendance directories"""
        print("\n📖 Migrating subjects...")
        
        if not os.path.exists(Config.ATTENDANCE_PATH):
            print("⚠️  No attendance directory found")
            return
        
        try:
            subjects = [d for d in os.listdir(Config.ATTENDANCE_PATH) 
                       if os.path.isdir(os.path.join(Config.ATTENDANCE_PATH, d))]
            
            print(f"Found {len(subjects)} subjects")
            
            for subject_name in subjects:
                # Check if subject already exists
                existing = self.db_service.get_subject_by_name(subject_name)
                if not existing:
                    subject = self.db_service.create_subject(subject_name, f"Migrated subject: {subject_name}")
                    if subject:
                        self.migrated_subjects += 1
                        print(f"✅ Migrated subject: {subject_name}")
                    else:
                        print(f"❌ Failed to migrate subject: {subject_name}")
                else:
                    print(f"⏭️  Subject already exists: {subject_name}")
            
            print(f"✅ Migrated {self.migrated_subjects} subjects")
            
        except Exception as e:
            print(f"❌ Error migrating subjects: {e}")
    
    def migrate_attendance_records(self):
        """Migrate attendance records from CSV files"""
        print("\n📊 Migrating attendance records...")
        
        if not os.path.exists(Config.ATTENDANCE_PATH):
            print("⚠️  No attendance directory found")
            return
        
        try:
            # Get all CSV files
            csv_files = glob.glob(f"{Config.ATTENDANCE_PATH}/**/*.csv", recursive=True)
            print(f"Found {len(csv_files)} attendance CSV files")
            
            for csv_file in csv_files:
                try:
                    # Extract subject from path
                    path_parts = csv_file.split(os.sep)
                    if len(path_parts) >= 2:
                        subject_name = path_parts[-2]  # Second to last part is subject
                        
                        # Get subject from database
                        subject = self.db_service.get_subject_by_name(subject_name)
                        if not subject:
                            print(f"⚠️  Subject not found: {subject_name}, skipping file: {csv_file}")
                            continue
                        
                        # Read CSV file
                        df = pd.read_csv(csv_file)
                        
                        # Extract date from filename
                        filename = os.path.basename(csv_file)
                        date_str = None
                        time_str = None
                        
                        # Try to extract date and time from filename
                        if '_' in filename:
                            parts = filename.replace('.csv', '').split('_')
                            if len(parts) >= 3:
                                date_str = parts[1]  # Date part
                                if len(parts) >= 4:
                                    time_str = f"{parts[2]}:{parts[3]}:{parts[4]}"  # Time part
                        
                        # Default to current date/time if not found
                        if not date_str:
                            date_str = datetime.now().strftime("%Y-%m-%d")
                        if not time_str:
                            time_str = datetime.now().strftime("%H:%M:%S")
                        
                        # Parse date and time
                        try:
                            attendance_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                            attendance_time = datetime.strptime(time_str, "%H:%M:%S").time()
                        except:
                            attendance_date = datetime.now().date()
                            attendance_time = datetime.now().time()
                        
                        # Migrate each record
                        for _, row in df.iterrows():
                            enrollment = str(row.get('Enrollment', ''))
                            name = str(row.get('Name', ''))
                            
                            if enrollment:
                                # Get student
                                student = self.db_service.get_student_by_enrollment(enrollment)
                                if student:
                                    # Create attendance record
                                    record = self.db_service.create_attendance_record(
                                        student['id'],
                                        subject['id'],
                                        attendance_date,
                                        attendance_time,
                                        'present'
                                    )
                                    if record:
                                        self.migrated_attendance += 1
                                    else:
                                        print(f"❌ Failed to create attendance record for {name}")
                                else:
                                    print(f"⚠️  Student not found: {enrollment}")
                        
                        print(f"✅ Migrated {len(df)} records from {filename}")
                        
                except Exception as file_error:
                    print(f"❌ Error processing file {csv_file}: {file_error}")
                    continue
            
            print(f"✅ Migrated {self.migrated_attendance} attendance records")
            
        except Exception as e:
            print(f"❌ Error migrating attendance records: {e}")
    
    def run_migration(self):
        """Run complete data migration"""
        print("=" * 60)
        print("Class Vision - Data Migration to Supabase")
        print("=" * 60)
        
        # Test connection first
        try:
            students = self.db_service.get_all_students()
            print("✅ Supabase connection successful!")
        except Exception as e:
            print(f"❌ Supabase connection failed: {e}")
            print("Please run setup_supabase.py first to configure your connection.")
            return
        
        # Run migrations
        self.migrate_students()
        self.migrate_subjects()
        self.migrate_attendance_records()
        
        # Summary
        print("\n" + "=" * 60)
        print("Migration Summary")
        print("=" * 60)
        print(f"✅ Students migrated: {self.migrated_students}")
        print(f"✅ Subjects migrated: {self.migrated_subjects}")
        print(f"✅ Attendance records migrated: {self.migrated_attendance}")
        
        if self.migrated_students > 0 or self.migrated_attendance > 0:
            print("\n🎉 Migration completed successfully!")
            print("You can now use the web application with Supabase backend.")
        else:
            print("\n⚠️  No data was migrated. This might be normal if:")
            print("- No existing data was found")
            print("- All data was already migrated")
            print("- There were errors during migration")

def main():
    """Main function"""
    migrator = DataMigrator()
    migrator.run_migration()

if __name__ == '__main__':
    main()
