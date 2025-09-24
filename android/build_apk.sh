#!/bin/bash

# ROLLIT Movie App - Android Build Script
# Builds optimized APK with TMDB integration

set -e  # Exit on any error

echo "🎬 ROLLIT Movie App - Android Build Script"
echo "=========================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Check if we're in the android directory
if [ ! -f "build.gradle" ] || [ ! -f "settings.gradle" ]; then
    echo -e "${RED}❌ Error: Please run this script from the android project root directory${NC}"
    echo "Expected files: build.gradle, settings.gradle"
    exit 1
fi

# Check for gradlew
if [ ! -f "gradlew" ]; then
    echo -e "${RED}❌ Error: gradlew not found. Please ensure Gradle wrapper is set up.${NC}"
    exit 1
fi

# Make gradlew executable
chmod +x gradlew

echo -e "${BLUE}📋 Build Configuration:${NC}"
echo "• Project: ROLLIT Movie App"
echo "• Target SDK: 34"
echo "• Min SDK: 21"
echo "• TMDB API: Integrated"
echo "• Cache: Enabled (50MB)"
echo "• Offline: Supported"
echo ""

# Function to build APK
build_apk() {
    local build_type=$1
    local build_cmd=$2
    
    echo -e "${YELLOW}🔨 Building $build_type APK...${NC}"
    echo "Command: ./gradlew $build_cmd"
    echo ""
    
    # Run the build
    if ./gradlew $build_cmd; then
        echo ""
        echo -e "${GREEN}✅ $build_type APK built successfully!${NC}"
        
        # Find and display APK location
        apk_path="app/build/outputs/apk/"
        if [ -d "$apk_path" ]; then
            echo -e "${BLUE}📱 APK Location:${NC}"
            find "$apk_path" -name "*.apk" -type f | while read apk; do
                size=$(du -h "$apk" | cut -f1)
                echo "  • $apk ($size)"
            done
        fi
    else
        echo -e "${RED}❌ $build_type build failed!${NC}"
        return 1
    fi
}

# Clean previous builds
echo -e "${YELLOW}🧹 Cleaning previous builds...${NC}"
./gradlew clean

# Check what type of build to perform
if [ "$1" = "release" ]; then
    echo -e "${BLUE}🚀 Building RELEASE APK (optimized)${NC}"
    build_apk "Release" "assembleRelease"
elif [ "$1" = "debug" ]; then
    echo -e "${BLUE}🔧 Building DEBUG APK (for testing)${NC}"
    build_apk "Debug" "assembleDebug"
else
    echo -e "${BLUE}🔧 Building both DEBUG and RELEASE APKs${NC}"
    echo ""
    
    # Build debug first
    build_apk "Debug" "assembleDebug"
    echo ""
    
    # Build release
    build_apk "Release" "assembleRelease"
fi

echo ""
echo -e "${GREEN}🎉 Build process completed!${NC}"
echo ""
echo -e "${BLUE}📋 APK Information:${NC}"
echo "• Debug APK: For testing and development"
echo "• Release APK: Optimized for production use"
echo "• Both APKs include full TMDB integration"
echo "• Offline mode supported with smart caching"
echo ""
echo -e "${BLUE}📱 Installation:${NC}"
echo "1. Transfer APK to your Android device"
echo "2. Enable 'Unknown Sources' in Settings > Security"
echo "3. Tap the APK file to install"
echo "4. Enjoy browsing movies with ROLLIT!"
echo ""
echo -e "${YELLOW}⚡ Performance Features:${NC}"
echo "• Fast loading with intelligent caching"
echo "• Offline support for previously viewed content"
echo "• Optimized image loading and memory management"
echo "• Real-time search with local and remote results"