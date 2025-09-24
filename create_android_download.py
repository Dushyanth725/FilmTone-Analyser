#!/usr/bin/env python3
"""
ROLLIT Android Project Download Creator
Creates a downloadable ZIP package of the complete Android project
"""

import os
import zipfile
import datetime
from pathlib import Path

def create_android_download():
    """Create a downloadable ZIP of the Android project"""
    
    print("🎬 Creating ROLLIT Android Project Download Package...")
    print("=" * 60)
    
    # Define source and output paths
    android_dir = Path("android")
    current_time = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    output_filename = f"ROLLIT_Android_Project_{current_time}.zip"
    
    if not android_dir.exists():
        print("❌ Error: Android directory not found!")
        print("   Please ensure the android/ folder exists in the current directory.")
        return False
    
    print(f"📁 Source: {android_dir}")
    print(f"📦 Output: {output_filename}")
    print()
    
    # Files to exclude from the ZIP
    exclude_patterns = {
        '.git', '.gitignore', '__pycache__', '*.pyc', '*.pyo',
        '.gradle', 'build', '.idea', '*.iml', 'local.properties',
        '.DS_Store', 'Thumbs.db', '*.tmp', '*.temp'
    }
    
    # Create the ZIP file
    total_files = 0
    total_size = 0
    
    try:
        with zipfile.ZipFile(output_filename, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
            
            # Add README for the download
            readme_content = """# ROLLIT Android Project - Complete Package

## 🚀 Quick Start
1. Extract this ZIP file
2. Open the `android` folder in Android Studio
3. Wait for Gradle sync to complete
4. Run `./build_apk.sh` or use Build → Build APK in Android Studio
5. Install the APK on your Android device

## 📱 What's Included
- Complete Android Studio project
- Pre-configured TMDB API integration
- Modern Material Design UI
- Smart caching and offline support
- Build scripts for easy APK generation
- Comprehensive documentation

## 🔑 API Key
TMDB API key is pre-configured: 05587a49fa63b39cc7421e2d3ca73bf9
No additional setup required!

## 📖 Documentation
See README.md in the android folder for complete setup instructions.

Built with ❤️ for movie enthusiasts
"""
            zipf.writestr("README_DOWNLOAD.txt", readme_content)
            
            # Walk through the android directory
            for root, dirs, files in os.walk(android_dir):
                # Filter out excluded directories
                dirs[:] = [d for d in dirs if not any(pattern in d for pattern in exclude_patterns)]
                
                for file in files:
                    # Skip excluded files
                    if any(pattern in file or file.endswith(pattern.replace('*', '')) 
                          for pattern in exclude_patterns):
                        continue
                    
                    file_path = Path(root) / file
                    
                    # Calculate relative path for ZIP
                    relative_path = file_path.relative_to('.')
                    
                    # Add file to ZIP
                    zipf.write(file_path, relative_path)
                    
                    # Update statistics
                    total_files += 1
                    total_size += file_path.stat().st_size
                    
                    # Show progress for important files
                    if any(ext in str(file_path) for ext in ['.kt', '.java', '.xml', '.gradle', '.md']):
                        print(f"  ✅ {relative_path}")
            
            # Add the download documentation
            zipf.write("ANDROID_PROJECT_DOWNLOAD.md", "ANDROID_PROJECT_DOWNLOAD.md")
            total_files += 1
    
    except Exception as e:
        print(f"❌ Error creating ZIP file: {e}")
        return False
    
    # Get final ZIP size
    zip_size = Path(output_filename).stat().st_size
    
    print()
    print("✅ Android project package created successfully!")
    print("=" * 60)
    print(f"📊 Package Statistics:")
    print(f"   • Total files: {total_files:,}")
    print(f"   • Source size: {total_size / 1024 / 1024:.1f} MB")
    print(f"   • ZIP size: {zip_size / 1024 / 1024:.1f} MB")
    print(f"   • Compression: {(1 - zip_size/total_size)*100:.1f}%")
    print()
    print(f"📦 Download file: {output_filename}")
    print()
    print("🎯 What's included:")
    print("   ✅ Complete Android Studio project")
    print("   ✅ Pre-configured TMDB API integration")
    print("   ✅ Modern Material Design UI")
    print("   ✅ Smart caching & offline support")
    print("   ✅ Build scripts for APK generation")
    print("   ✅ Comprehensive documentation")
    print()
    print("🚀 To use:")
    print("   1. Extract the ZIP file")
    print("   2. Open 'android' folder in Android Studio")
    print("   3. Run './build_apk.sh' to generate APK")
    print("   4. Install APK on your Android device")
    print()
    print("🎬 Enjoy building your movie app!")
    
    return True

if __name__ == "__main__":
    success = create_android_download()
    exit(0 if success else 1)