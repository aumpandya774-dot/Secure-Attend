#!/usr/bin/env python3
"""
Quick Supabase Setup for Class Vision
This script helps you set up Supabase integration quickly
"""

import os
import webbrowser

def main():
    print("=" * 60)
    print("Class Vision - Quick Supabase Setup")
    print("=" * 60)
    
    print("\n🚀 Let's set up Supabase for your attendance system!")
    
    print("\n📋 Step 1: Create Supabase Project")
    print("1. I'll open Supabase for you")
    print("2. Click 'New Project'")
    print("3. Name it: 'class-vision-attendance'")
    print("4. Choose a strong database password")
    print("5. Select your region")
    print("6. Click 'Create new project'")
    
    input("\nPress Enter to open Supabase...")
    webbrowser.open("https://supabase.com/dashboard")
    
    print("\n📋 Step 2: Get Your Credentials")
    print("1. In your Supabase dashboard, go to Settings → API")
    print("2. Copy the Project URL and anon key")
    
    print("\n📋 Step 3: Enter Your Credentials")
    
    url = input("\nEnter your Supabase Project URL: ").strip()
    if not url:
        print("❌ URL is required!")
        return
    
    anon_key = input("Enter your Supabase anon key: ").strip()
    if not anon_key:
        print("❌ Anon key is required!")
        return
    
    service_key = input("Enter your service role key (optional): ").strip()
    
    # Create .env file
    env_content = f"""# Supabase Configuration
SUPABASE_URL={url}
SUPABASE_KEY={anon_key}
SUPABASE_SERVICE_ROLE_KEY={service_key}

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=dev-secret-key-change-in-production

# Database Configuration (fallback)
DATABASE_URL=sqlite:///attendance.db
"""
    
    try:
        with open('.env', 'w') as f:
            f.write(env_content)
        print("✅ .env file created successfully!")
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return
    
    print("\n📋 Step 4: Set Up Database Schema")
    print("1. In your Supabase dashboard, go to SQL Editor")
    print("2. Copy the contents of 'database/schema.sql'")
    print("3. Paste and run the SQL script")
    
    input("\nPress Enter to open SQL Editor...")
    webbrowser.open(f"{url.replace('https://', 'https://supabase.com/dashboard/project/')}/sql")
    
    print("\n📋 Step 5: Test Your Setup")
    print("Run this command to test your setup:")
    print("python test_supabase_integration.py")
    
    print("\n📋 Step 6: Run Your Application")
    print("Run this command to start your app:")
    print("python app.py")
    
    print("\n🎉 Setup Complete!")
    print("Your Class Vision attendance system is ready with Supabase!")

if __name__ == '__main__':
    main()

