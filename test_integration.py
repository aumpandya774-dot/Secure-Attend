#!/usr/bin/env python3
"""
Integration Test Script for Class Vision Web Application
Tests the basic functionality of the web interface
"""

import os
import sys
import requests
import time
import json
from threading import Thread
import subprocess

class IntegrationTester:
    def __init__(self):
        self.base_url = "http://localhost:5000"
        self.app_process = None
        
    def start_app(self):
        """Start the Flask application"""
        print("Starting Flask application...")
        try:
            self.app_process = subprocess.Popen([
                sys.executable, 'app.py'
            ], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            
            # Wait for app to start
            time.sleep(5)
            print("✓ Flask application started")
            return True
        except Exception as e:
            print(f"✗ Failed to start Flask application: {e}")
            return False
    
    def stop_app(self):
        """Stop the Flask application"""
        if self.app_process:
            self.app_process.terminate()
            self.app_process.wait()
            print("✓ Flask application stopped")
    
    def test_homepage(self):
        """Test if homepage loads"""
        try:
            response = requests.get(self.base_url, timeout=10)
            if response.status_code == 200:
                print("✓ Homepage loads successfully")
                return True
            else:
                print(f"✗ Homepage failed with status: {response.status_code}")
                return False
        except Exception as e:
            print(f"✗ Homepage test failed: {e}")
            return False
    
    def test_api_endpoints(self):
        """Test API endpoints"""
        endpoints = [
            ('/api/dashboard', 'GET'),
            ('/api/subjects', 'GET'),
            ('/api/records', 'GET')
        ]
        
        results = []
        for endpoint, method in endpoints:
            try:
                if method == 'GET':
                    response = requests.get(f"{self.base_url}{endpoint}", timeout=10)
                else:
                    response = requests.post(f"{self.base_url}{endpoint}", timeout=10)
                
                if response.status_code == 200:
                    print(f"✓ {endpoint} endpoint working")
                    results.append(True)
                else:
                    print(f"✗ {endpoint} endpoint failed with status: {response.status_code}")
                    results.append(False)
            except Exception as e:
                print(f"✗ {endpoint} endpoint test failed: {e}")
                results.append(False)
        
        return all(results)
    
    def test_file_structure(self):
        """Test if required files and directories exist"""
        required_files = [
            'app.py',
            'templates/index.html',
            'static/css/style.css',
            'static/js/app.js',
            'requirements.txt',
            'run_web_app.py'
        ]
        
        required_dirs = [
            'templates',
            'static',
            'static/css',
            'static/js',
            'TrainingImage',
            'TrainingImageLabel',
            'StudentDetails',
            'Attendance'
        ]
        
        results = []
        
        # Check files
        for file_path in required_files:
            if os.path.exists(file_path):
                print(f"✓ {file_path} exists")
                results.append(True)
            else:
                print(f"✗ {file_path} missing")
                results.append(False)
        
        # Check directories
        for dir_path in required_dirs:
            if os.path.exists(dir_path) and os.path.isdir(dir_path):
                print(f"✓ {dir_path} directory exists")
                results.append(True)
            else:
                print(f"✗ {dir_path} directory missing")
                results.append(False)
        
        return all(results)
    
    def test_dependencies(self):
        """Test if required Python packages are installed"""
        required_packages = [
            'flask',
            'flask_cors',
            'opencv-python',
            'numpy',
            'pandas',
            'pillow'
        ]
        
        results = []
        for package in required_packages:
            try:
                __import__(package.replace('-', '_'))
                print(f"✓ {package} is installed")
                results.append(True)
            except ImportError:
                print(f"✗ {package} is not installed")
                results.append(False)
        
        return all(results)
    
    def run_all_tests(self):
        """Run all integration tests"""
        print("=" * 60)
        print("Class Vision - Integration Test Suite")
        print("=" * 60)
        
        test_results = []
        
        # Test 1: File structure
        print("\n1. Testing file structure...")
        test_results.append(self.test_file_structure())
        
        # Test 2: Dependencies
        print("\n2. Testing dependencies...")
        test_results.append(self.test_dependencies())
        
        # Test 3: Start application
        print("\n3. Starting application...")
        if not self.start_app():
            print("Cannot proceed with API tests - application failed to start")
            return False
        
        # Test 4: Homepage
        print("\n4. Testing homepage...")
        test_results.append(self.test_homepage())
        
        # Test 5: API endpoints
        print("\n5. Testing API endpoints...")
        test_results.append(self.test_api_endpoints())
        
        # Stop application
        self.stop_app()
        
        # Summary
        print("\n" + "=" * 60)
        print("TEST SUMMARY")
        print("=" * 60)
        
        passed = sum(test_results)
        total = len(test_results)
        
        print(f"Tests passed: {passed}/{total}")
        
        if passed == total:
            print("🎉 All tests passed! The web application is ready to use.")
            print("\nTo start the application:")
            print("  python run_web_app.py")
            print("  or")
            print("  python app.py")
            print("\nThen open http://localhost:5000 in your browser")
        else:
            print("❌ Some tests failed. Please check the issues above.")
        
        return passed == total

def main():
    """Main function"""
    tester = IntegrationTester()
    success = tester.run_all_tests()
    sys.exit(0 if success else 1)

if __name__ == '__main__':
    main()
