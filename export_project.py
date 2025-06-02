"""
ROLLIT Project Export Tool
Creates a downloadable package of your enhanced movie recommendation app
"""

import os
import zipfile
import shutil
from datetime import datetime

def create_project_export():
    """Create a zip file with all project files for download"""
    
    # Create export directory
    export_dir = "rollit_export"
    if os.path.exists(export_dir):
        shutil.rmtree(export_dir)
    os.makedirs(export_dir)
    
    # Files to include in export
    files_to_export = [
        # Core application files
        "main.py",
        "app.py", 
        "routes.py",
        "models.py",
        "requirements.txt",
        "pyproject.toml",
        
        # Database and security
        "api_protection.py",
        "admin_dashboard.py",
        "database_config.py",
        "postgresql_migration.py",
        "enhanced_database_migration.py",
        
        # Services
        "services/tmdb_service.py",
        "services/gemini_service.py",
        "services/instagram_story_service.py",
        
        # Other utilities
        "image_optimizer.py",
    ]
    
    # Directories to export
    dirs_to_export = [
        "templates",
        "static"
    ]
    
    print("📦 Creating ROLLIT project export...")
    
    # Copy individual files
    for file_path in files_to_export:
        if os.path.exists(file_path):
            dest_path = os.path.join(export_dir, file_path)
            os.makedirs(os.path.dirname(dest_path), exist_ok=True)
            shutil.copy2(file_path, dest_path)
            print(f"✅ Exported: {file_path}")
        else:
            print(f"⚠️ File not found: {file_path}")
    
    # Copy directories
    for dir_path in dirs_to_export:
        if os.path.exists(dir_path):
            dest_path = os.path.join(export_dir, dir_path)
            shutil.copytree(dir_path, dest_path)
            print(f"✅ Exported directory: {dir_path}")
        else:
            print(f"⚠️ Directory not found: {dir_path}")
    
    # Create setup instructions
    setup_instructions = """
# ROLLIT Movie Recommendation App
## Enhanced with Permanent Database & API Security

### Features Implemented:
✅ Permanent PostgreSQL database (up to 100GB)
✅ API usage tracking and quotas
✅ Security event monitoring
✅ User authentication and profiles
✅ Gemini AI-powered recommendations
✅ TMDB integration for movie data
✅ Admin dashboard for monitoring
✅ Rate limiting and origin protection

### Setup Instructions:

1. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Environment Variables:**
   Create a `.env` file with:
   ```
   DATABASE_URL=your_postgresql_database_url
   TMDB_API_KEY=your_tmdb_api_key
   GEMINI_API_KEY=your_gemini_api_key
   SESSION_SECRET=your_secret_key_for_sessions
   ```

3. **Database Setup:**
   ```bash
   python postgresql_migration.py
   ```

4. **Run Application:**
   ```bash
   python main.py
   # or
   gunicorn --bind 0.0.0.0:5000 main:app
   ```

### API Security Features:
- Origin verification for all API endpoints
- Rate limiting to prevent abuse
- User quota management
- Security event logging
- Database usage tracking

### Admin Dashboard:
Access `/admin/dashboard` to monitor:
- Database statistics
- API usage trends
- Security events
- User management

### Database Schema:
- Users with extended profiles
- Movie interactions (likes, watchlist)
- API usage logs
- Security event tracking
- Recommendation history

### Deployment:
This app is ready for production deployment on platforms like:
- Replit
- Heroku
- AWS
- Google Cloud Platform
- DigitalOcean

### Support:
For issues or questions, refer to the database configuration files and admin dashboard for monitoring.
"""
    
    with open(os.path.join(export_dir, "README.md"), "w") as f:
        f.write(setup_instructions)
    
    # Create .env template
    env_template = """# ROLLIT Environment Variables
# Copy this file to .env and fill in your actual values

# Database Configuration
DATABASE_URL=postgresql://username:password@host:port/database_name

# API Keys
TMDB_API_KEY=your_tmdb_api_key_here
GEMINI_API_KEY=your_gemini_api_key_here

# Security
SESSION_SECRET=your_secure_random_string_here

# Optional: Admin Settings
ADMIN_EMAIL=your_admin_email@example.com
"""
    
    with open(os.path.join(export_dir, ".env.template"), "w") as f:
        f.write(env_template)
    
    # Create zip file
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    zip_filename = f"rollit_enhanced_{timestamp}.zip"
    
    with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for root, dirs, files in os.walk(export_dir):
            for file in files:
                file_path = os.path.join(root, file)
                arcname = os.path.relpath(file_path, export_dir)
                zipf.write(file_path, arcname)
    
    # Clean up temporary directory
    shutil.rmtree(export_dir)
    
    print(f"\n🎉 Export completed!")
    print(f"📁 Created: {zip_filename}")
    print(f"💾 Size: {os.path.getsize(zip_filename) / 1024 / 1024:.1f} MB")
    print(f"\n📥 Download your enhanced ROLLIT app!")
    
    return zip_filename

if __name__ == "__main__":
    create_project_export()