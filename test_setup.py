#!/usr/bin/env python3
"""
Test script to verify AI Parking Spot Detector setup
"""

import sys
import os
from pathlib import Path

def test_imports():
    """Test if all required packages can be imported"""
    print("Testing package imports...")
    
    try:
        import flask
        print("✅ Flask imported successfully")
    except ImportError:
        print("❌ Flask not found - run: pip install flask")
        return False
    
    try:
        import cv2
        print("✅ OpenCV imported successfully")
    except ImportError:
        print("❌ OpenCV not found - run: pip install opencv-python")
        return False
    
    try:
        import ultralytics
        print("✅ Ultralytics imported successfully")
    except ImportError:
        print("❌ Ultralytics not found - run: pip install ultralytics")
        return False
    
    try:
        import google.generativeai
        print("✅ Google Generative AI imported successfully")
    except ImportError:
        print("❌ Google Generative AI not found - run: pip install google-generativeai")
        return False
    
    try:
        import numpy
        print("✅ NumPy imported successfully")
    except ImportError:
        print("❌ NumPy not found - run: pip install numpy")
        return False
    
    try:
        from PIL import Image
        print("✅ Pillow imported successfully")
    except ImportError:
        print("❌ Pillow not found - run: pip install pillow")
        return False
    
    return True

def test_yolo_model():
    """Test if YOLO model can be loaded"""
    print("\nTesting YOLO model...")
    
    try:
        from ultralytics import YOLO
        model = YOLO('yolov8n.pt')
        print("✅ YOLO model loaded successfully")
        return True
    except Exception as e:
        print(f"❌ YOLO model failed to load: {e}")
        return False

def test_gemini_api():
    """Test if Gemini API key is configured"""
    print("\nTesting Gemini API configuration...")
    
    # Check if .env file exists
    env_file = Path('.env')
    if not env_file.exists():
        print("❌ .env file not found")
        return False
    
    # Load environment variables
    from dotenv import load_dotenv
    load_dotenv()
    
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key or api_key == 'your_gemini_api_key_here':
        print("❌ Gemini API key not configured in .env file")
        return False
    
    print("✅ Gemini API key configured")
    return True

def test_flask_app():
    """Test if Flask app can be imported"""
    print("\nTesting Flask application...")
    
    try:
        from app import app
        print("✅ Flask app imported successfully")
        return True
    except Exception as e:
        print(f"❌ Flask app failed to import: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 AI Parking Spot Detector - Setup Test")
    print("=" * 50)
    
    all_tests_passed = True
    
    # Test imports
    if not test_imports():
        all_tests_passed = False
    
    # Test YOLO model
    if not test_yolo_model():
        all_tests_passed = False
    
    # Test Gemini API
    if not test_gemini_api():
        all_tests_passed = False
    
    # Test Flask app
    if not test_flask_app():
        all_tests_passed = False
    
    print("\n" + "=" * 50)
    
    if all_tests_passed:
        print("🎉 All tests passed! Your setup is ready.")
        print("Run 'python run.py' to start the application")
    else:
        print("❌ Some tests failed. Please fix the issues above.")
        print("Run 'pip install -r requirements.txt' to install dependencies")
        print("Edit .env file to configure your Gemini API key")
    
    return all_tests_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)

