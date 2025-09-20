#!/usr/bin/env python3
"""
Startup script for AI Parking Spot Detector
Handles environment setup and starts the Flask application
"""

import os
import sys
import subprocess
from pathlib import Path

def check_requirements():
    """Check if all required packages are installed"""
    try:
        import flask
        import cv2
        import ultralytics
        import google.generativeai
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("Please run: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists and has required variables"""
    env_file = Path('.env')
    if not env_file.exists():
        print("⚠️  .env file not found")
        print("Creating .env file from template...")
        
        # Create .env file from template
        with open('env_example.txt', 'r') as template:
            content = template.read()
        
        with open('.env', 'w') as env:
            env.write(content)
        
        print("📝 Please edit .env file and add your Gemini API key")
        print("Get your API key from: https://makersuite.google.com/app/apikey")
        return False
    
    # Check if GEMINI_API_KEY is set
    with open('.env', 'r') as f:
        content = f.read()
        if 'your_gemini_api_key_here' in content:
            print("⚠️  Please set your Gemini API key in .env file")
            return False
    
    print("✅ Environment file configured")
    return True

def download_yolo_model():
    """Download YOLO model if not present"""
    try:
        from ultralytics import YOLO
        model = YOLO('yolov8n.pt')
        print("✅ YOLO model ready")
        return True
    except Exception as e:
        print(f"❌ Error loading YOLO model: {e}")
        return False

def main():
    """Main startup function"""
    print("🚗 AI Parking Spot Detector")
    print("=" * 40)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check environment
    if not check_env_file():
        print("\n📋 Setup Instructions:")
        print("1. Edit .env file and add your Gemini API key")
        print("2. Run this script again")
        sys.exit(1)
    
    # Download YOLO model
    if not download_yolo_model():
        print("❌ Failed to load YOLO model")
        sys.exit(1)
    
    print("\n🚀 Starting AI Parking Spot Detector...")
    print("📍 Web interface will be available at: http://localhost:5000")
    print("🛑 Press Ctrl+C to stop the server")
    print("-" * 40)
    
    # Start Flask app
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5000)
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

