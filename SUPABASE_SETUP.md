# Supabase Integration Setup Guide

This guide will help you integrate your Class Vision Attendance Management System with Supabase for a robust, cloud-based database solution.

## 🚀 Quick Start

### 1. Create Supabase Project

1. Go to [https://supabase.com](https://supabase.com)
2. Sign up or log in to your account
3. Click "New Project"
4. Choose your organization
5. Enter project details:
   - **Name**: `class-vision-attendance`
   - **Database Password**: Choose a strong password
   - **Region**: Select closest to your location
6. Click "Create new project"
7. Wait for the project to be set up (2-3 minutes)

### 2. Get Your Credentials

1. In your Supabase dashboard, go to **Settings** → **API**
2. Copy the following values:
   - **Project URL** (e.g., `https://your-project.supabase.co`)
   - **anon public** key
   - **service_role** key (optional, for admin operations)

### 3. Configure Your Application

Run the setup script:

```bash
python setup_supabase.py
```

Follow the prompts to enter your Supabase credentials. This will create a `.env` file with your configuration.

### 4. Set Up Database Schema

1. In your Supabase dashboard, go to **SQL Editor**
2. Open the file `database/schema.sql` in your project
3. Copy the entire contents
4. Paste into the SQL Editor
5. Click **Run** to execute the schema

This will create all necessary tables, views, and indexes.

### 5. Test the Integration

```bash
python app.py
```

Open your browser to `http://localhost:5000` and test the application.

## 📊 Database Schema

The Supabase integration includes the following tables:

### Core Tables

- **`students`** - Student information
- **`subjects`** - Subject/course information  
- **`attendance_records`** - Individual attendance records
- **`attendance_sessions`** - Attendance session management
- **`student_images`** - Face recognition training images
- **`system_settings`** - Application configuration

### Views

- **`attendance_summary`** - Combined attendance data with student and subject info
- **`daily_attendance_stats`** - Daily attendance statistics by subject

## 🔄 Data Migration

If you have existing CSV data, migrate it to Supabase:

```bash
python migrate_data.py
```

This will:
- Migrate students from `StudentDetails/studentdetails.csv`
- Migrate subjects from attendance directories
- Migrate all attendance records from CSV files

## 🛠️ Configuration Options

### Environment Variables

Create a `.env` file with:

```env
# Supabase Configuration
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_ROLE_KEY=your-service-role-key

# Flask Configuration
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key

# Database Configuration (fallback)
DATABASE_URL=sqlite:///attendance.db
```

### System Settings

The application includes configurable settings in the `system_settings` table:

- `face_recognition_threshold` - Confidence threshold for face recognition (default: 70)
- `max_training_images` - Maximum training images per student (default: 50)
- `attendance_session_timeout` - Session timeout in seconds (default: 20)
- `system_name` - Application name (default: "Class Vision")

## 🔒 Security Features

### Row Level Security (RLS)

All tables have Row Level Security enabled with policies for:
- Public read access (adjust based on your needs)
- Public insert/update/delete access (for development)

### Authentication (Optional)

For production use, consider implementing:
- User authentication with Supabase Auth
- Role-based access control
- API key authentication

## 📈 Performance Optimization

### Indexes

The schema includes optimized indexes for:
- Student enrollment lookups
- Date-based attendance queries
- Subject-based filtering

### Views

Pre-built views provide:
- Optimized attendance summaries
- Daily statistics calculations
- Efficient data aggregation

## 🔧 Troubleshooting

### Common Issues

**Connection Failed**
- Verify your Supabase URL and keys
- Check if your project is active
- Ensure internet connectivity

**Tables Don't Exist**
- Run the schema.sql script in Supabase SQL Editor
- Check for any SQL errors in the execution

**Data Not Loading**
- Check browser console for errors
- Verify API endpoints are responding
- Check Supabase logs in the dashboard

**Face Recognition Not Working**
- Ensure local image files are still accessible
- Check if the training model file exists
- Verify camera permissions

### Fallback Mode

The application includes fallback mechanisms:
- If Supabase is unavailable, it falls back to CSV files
- Local image storage is maintained for face recognition
- All operations continue to work offline

## 🚀 Production Deployment

### Environment Setup

1. Set `FLASK_ENV=production`
2. Use a strong `SECRET_KEY`
3. Configure proper CORS settings
4. Set up SSL/HTTPS

### Database Security

1. Enable Row Level Security policies
2. Implement proper authentication
3. Set up database backups
4. Monitor usage and performance

### Scaling Considerations

- Supabase handles automatic scaling
- Consider connection pooling for high traffic
- Monitor API rate limits
- Set up proper error handling and logging

## 📞 Support

For issues with:
- **Supabase**: Check [Supabase Documentation](https://supabase.com/docs)
- **Application**: Check the main README.md
- **Face Recognition**: Verify OpenCV installation and camera access

## 🎯 Benefits of Supabase Integration

- **Cloud Storage**: No local database management
- **Real-time Updates**: Live data synchronization
- **Scalability**: Automatic scaling with usage
- **Backup & Recovery**: Built-in data protection
- **API Access**: RESTful API for all operations
- **Dashboard**: Web-based data management
- **Security**: Enterprise-grade security features
