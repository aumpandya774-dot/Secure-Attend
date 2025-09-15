#!/usr/bin/env python3
"""
Supabase Setup Script for Class Vision Attendance Management System
This script helps you set up Supabase integration
"""

import os
import sys
from supabase import create_client, Client

def create_env_file():
    """Create .env file with Supabase configuration"""
    print("=" * 60)
    print("Supabase Configuration Setup")
    print("=" * 60)
    
    print("\nTo get your Supabase credentials:")
    print("1. Go to https://supabase.com")
    print("2. Create a new project or select existing project")
    print("3. Go to Settings > API")
    print("4. Copy the Project URL and anon/public key")
    
    print("\nEnter your Supabase credentials:")
    
    url = input("Supabase Project URL: ").strip()
    if not url:
        print("❌ URL is required!")
        return False
    
    anon_key = input("Supabase Anon Key: ").strip()
    if not anon_key:
        print("❌ Anon key is required!")
        return False
    
    service_key = input("Supabase Service Role Key (optional): ").strip()
    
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
        return True
    except Exception as e:
        print(f"❌ Error creating .env file: {e}")
        return False

def test_supabase_connection():
    """Test Supabase connection"""
    print("\n" + "=" * 60)
    print("Testing Supabase Connection")
    print("=" * 60)
    
    try:
        from config import Config
        
        if not Config.SUPABASE_URL or Config.SUPABASE_URL == 'https://your-project.supabase.co':
            print("❌ Please configure Supabase credentials first!")
            return False
        
        # Test connection
        supabase: Client = create_client(Config.SUPABASE_URL, Config.SUPABASE_KEY)
        
        # Try to access a table (this will fail if tables don't exist, but connection will work)
        try:
            result = supabase.table('students').select('id').limit(1).execute()
            print("✅ Supabase connection successful!")
            print("✅ Database tables are accessible!")
            return True
        except Exception as table_error:
            if "relation" in str(table_error).lower() or "does not exist" in str(table_error).lower():
                print("✅ Supabase connection successful!")
                print("⚠️  Database tables don't exist yet. Run the schema setup.")
                return True
            else:
                print(f"❌ Database access error: {table_error}")
                return False
                
    except Exception as e:
        print(f"❌ Connection failed: {e}")
        return False

def setup_database_schema():
    """Setup database schema"""
    print("\n" + "=" * 60)
    print("Database Schema Setup")
    print("=" * 60)
    
    print("To set up the database schema:")
    print("1. Go to your Supabase project dashboard")
    print("2. Navigate to SQL Editor")
    print("3. Copy the contents of database/schema.sql")
    print("4. Paste and run the SQL script")
    print("5. This will create all necessary tables and views")
    
    schema_file = "database/schema.sql"
    if os.path.exists(schema_file):
        print(f"\n✅ Schema file found: {schema_file}")
        try:
            with open(schema_file, 'r') as f:
                schema_content = f.read()
            print(f"📄 Schema file contains {len(schema_content)} characters")
            print("📋 You can copy this content to Supabase SQL Editor")
        except Exception as e:
            print(f"❌ Error reading schema file: {e}")
    else:
        print(f"❌ Schema file not found: {schema_file}")

def migrate_existing_data():
    """Migrate existing CSV data to Supabase"""
    print("\n" + "=" * 60)
    print("Data Migration")
    print("=" * 60)
    
    print("To migrate existing data from CSV files:")
    print("1. Ensure Supabase is set up and connected")
    print("2. Run: python migrate_data.py")
    print("3. This will transfer all existing students and attendance data")

def main():
    """Main setup function"""
    print("Class Vision - Supabase Setup")
    print("This script will help you configure Supabase integration")
    
    # Check if .env exists
    if os.path.exists('.env'):
        print("\n✅ .env file already exists")
        overwrite = input("Do you want to reconfigure? (y/N): ").strip().lower()
        if overwrite != 'y':
            print("Using existing configuration...")
        else:
            if not create_env_file():
                return
    else:
        if not create_env_file():
            return
    
    # Test connection
    if test_supabase_connection():
        print("\n🎉 Supabase setup completed successfully!")
        
        # Show next steps
        print("\n" + "=" * 60)
        print("Next Steps")
        print("=" * 60)
        print("1. Set up database schema (see instructions above)")
        print("2. Run the application: python app.py")
        print("3. Access the web interface at http://localhost:5000")
        print("4. Optionally migrate existing data")
        
        setup_database_schema()
        migrate_existing_data()
        
    else:
        print("\n❌ Setup failed. Please check your credentials and try again.")
        print("\nTroubleshooting:")
        print("- Verify your Supabase URL and keys")
        print("- Check if your Supabase project is active")
        print("- Ensure you have internet connection")

if __name__ == '__main__':
    main()
