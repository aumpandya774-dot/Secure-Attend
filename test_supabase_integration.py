#!/usr/bin/env python3
"""
Supabase Integration Test Script
Tests the complete Supabase integration for Class Vision
"""

import os
import sys
import requests
import time
from datetime import datetime, date, time as dt_time
from database.models import SupabaseService
from config import Config

class SupabaseIntegrationTester:
    def __init__(self):
        self.db_service = SupabaseService()
        self.base_url = "http://localhost:5000"
        self.test_results = []
    
    def log_test(self, test_name, success, message=""):
        """Log test result"""
        status = "✅ PASS" if success else "❌ FAIL"
        result = f"{status} {test_name}"
        if message:
            result += f" - {message}"
        print(result)
        self.test_results.append({
            'test': test_name,
            'success': success,
            'message': message
        })
    
    def test_supabase_connection(self):
        """Test Supabase connection"""
        try:
            # Test basic connection
            students = self.db_service.get_all_students()
            self.log_test("Supabase Connection", True, f"Connected successfully")
            return True
        except Exception as e:
            self.log_test("Supabase Connection", False, str(e))
            return False
    
    def test_database_operations(self):
        """Test basic database operations"""
        try:
            # Test student creation
            test_student = self.db_service.create_student(
                "TEST001", 
                "Test Student", 
                "test@example.com"
            )
            if test_student:
                self.log_test("Student Creation", True, f"Created student: {test_student['name']}")
                
                # Test student retrieval
                retrieved = self.db_service.get_student_by_enrollment("TEST001")
                if retrieved:
                    self.log_test("Student Retrieval", True, f"Retrieved: {retrieved['name']}")
                else:
                    self.log_test("Student Retrieval", False, "Student not found")
                
                # Test subject creation
                test_subject = self.db_service.create_subject("Test Subject", "Test Description")
                if test_subject:
                    self.log_test("Subject Creation", True, f"Created subject: {test_subject['name']}")
                    
                    # Test attendance record creation
                    attendance_record = self.db_service.create_attendance_record(
                        test_student['id'],
                        test_subject['id'],
                        date.today(),
                        dt_time.now().time(),
                        'present',
                        95.5
                    )
                    if attendance_record:
                        self.log_test("Attendance Record Creation", True, "Record created successfully")
                    else:
                        self.log_test("Attendance Record Creation", False, "Failed to create record")
                else:
                    self.log_test("Subject Creation", False, "Failed to create subject")
            else:
                self.log_test("Student Creation", False, "Failed to create student")
                
        except Exception as e:
            self.log_test("Database Operations", False, str(e))
    
    def test_api_endpoints(self):
        """Test API endpoints"""
        endpoints_to_test = [
            ('/api/dashboard', 'GET'),
            ('/api/subjects', 'GET'),
            ('/api/records', 'GET')
        ]
        
        for endpoint, method in endpoints_to_test:
            try:
                if method == 'GET':
                    response = requests.get(f"{self.base_url}{endpoint}", timeout=10)
                else:
                    response = requests.post(f"{self.base_url}{endpoint}", timeout=10)
                
                if response.status_code == 200:
                    data = response.json()
                    if 'error' in data:
                        self.log_test(f"API {endpoint}", False, data['error'])
                    else:
                        self.log_test(f"API {endpoint}", True, f"Status: {response.status_code}")
                else:
                    self.log_test(f"API {endpoint}", False, f"Status: {response.status_code}")
                    
            except requests.exceptions.ConnectionError:
                self.log_test(f"API {endpoint}", False, "Connection refused - is the app running?")
            except Exception as e:
                self.log_test(f"API {endpoint}", False, str(e))
    
    def test_dashboard_data(self):
        """Test dashboard data retrieval"""
        try:
            stats = self.db_service.get_dashboard_stats()
            required_keys = ['total_students', 'total_subjects', 'today_attendance', 'attendance_rate']
            
            if all(key in stats for key in required_keys):
                self.log_test("Dashboard Stats", True, f"Stats: {stats}")
            else:
                self.log_test("Dashboard Stats", False, f"Missing keys: {required_keys}")
                
        except Exception as e:
            self.log_test("Dashboard Stats", False, str(e))
    
    def test_chart_data(self):
        """Test chart data generation"""
        try:
            chart_data = self.db_service.get_chart_data(days=7)
            required_keys = ['labels', 'values']
            
            if all(key in chart_data for key in required_keys):
                self.log_test("Chart Data", True, f"Generated {len(chart_data['labels'])} data points")
            else:
                self.log_test("Chart Data", False, f"Missing keys: {required_keys}")
                
        except Exception as e:
            self.log_test("Chart Data", False, str(e))
    
    def test_attendance_summary(self):
        """Test attendance summary view"""
        try:
            summary = self.db_service.get_attendance_summary()
            self.log_test("Attendance Summary", True, f"Retrieved {len(summary)} records")
        except Exception as e:
            self.log_test("Attendance Summary", False, str(e))
    
    def test_daily_stats(self):
        """Test daily attendance statistics"""
        try:
            stats = self.db_service.get_daily_attendance_stats()
            self.log_test("Daily Stats", True, f"Retrieved {len(stats)} daily records")
        except Exception as e:
            self.log_test("Daily Stats", False, str(e))
    
    def cleanup_test_data(self):
        """Clean up test data"""
        try:
            # Delete test student
            test_student = self.db_service.get_student_by_enrollment("TEST001")
            if test_student:
                self.db_service.delete_student(test_student['id'])
                self.log_test("Cleanup", True, "Test data cleaned up")
            else:
                self.log_test("Cleanup", True, "No test data to clean up")
        except Exception as e:
            self.log_test("Cleanup", False, str(e))
    
    def run_all_tests(self):
        """Run all integration tests"""
        print("=" * 60)
        print("Class Vision - Supabase Integration Tests")
        print("=" * 60)
        
        # Test Supabase connection
        if not self.test_supabase_connection():
            print("\n❌ Supabase connection failed. Please check your configuration.")
            print("Run 'python setup_supabase.py' to configure Supabase.")
            return False
        
        print("\n" + "=" * 40)
        print("Database Operations Tests")
        print("=" * 40)
        self.test_database_operations()
        
        print("\n" + "=" * 40)
        print("API Endpoint Tests")
        print("=" * 40)
        self.test_api_endpoints()
        
        print("\n" + "=" * 40)
        print("Data Retrieval Tests")
        print("=" * 40)
        self.test_dashboard_data()
        self.test_chart_data()
        self.test_attendance_summary()
        self.test_daily_stats()
        
        print("\n" + "=" * 40)
        print("Cleanup")
        print("=" * 40)
        self.cleanup_test_data()
        
        # Summary
        print("\n" + "=" * 60)
        print("Test Summary")
        print("=" * 60)
        
        passed = sum(1 for result in self.test_results if result['success'])
        total = len(self.test_results)
        
        print(f"Tests passed: {passed}/{total}")
        
        if passed == total:
            print("🎉 All tests passed! Supabase integration is working correctly.")
            print("\nYour application is ready to use with Supabase backend.")
        else:
            print("❌ Some tests failed. Please check the issues above.")
            print("\nFailed tests:")
            for result in self.test_results:
                if not result['success']:
                    print(f"  - {result['test']}: {result['message']}")
        
        return passed == total

def main():
    """Main function"""
    tester = SupabaseIntegrationTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
