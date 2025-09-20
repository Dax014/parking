# 🚀 Installation Guide - AI Parking Spot Detector

## Quick Start (3 steps)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get Gemini API Key
1. Go to [Google AI Studio](https://makersuite.google.com/app/apikey)
2. Create a new API key
3. Copy the key

### 3. Configure Environment
```bash
# Copy the environment template
copy env_example.txt .env

# Edit .env file and add your API key
# Replace 'your_gemini_api_key_here' with your actual key
```

### 4. Run the Application
```bash
python run.py
```

## Detailed Installation

### Prerequisites
- Python 3.8 or higher
- pip package manager
- Internet connection (for downloading YOLO model)

### Step-by-Step Installation

1. **Clone or Download the Project**
   ```bash
   # If using git
   git clone <repository-url>
   cd parking
   
   # Or simply download and extract the files
   ```

2. **Create Virtual Environment (Recommended)**
   ```bash
   python -m venv parking_env
   
   # On Windows
   parking_env\Scripts\activate
   
   # On macOS/Linux
   source parking_env/bin/activate
   ```

3. **Install Python Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Get Gemini API Key**
   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Sign in with your Google account
   - Click "Create API Key"
   - Copy the generated key

5. **Configure Environment Variables**
   ```bash
   # Copy the template
   copy env_example.txt .env
   
   # Edit .env file
   # Replace 'your_gemini_api_key_here' with your actual API key
   ```

6. **Test the Setup**
   ```bash
   python test_setup.py
   ```

7. **Run the Application**
   ```bash
   python run.py
   ```

8. **Open in Browser**
   Navigate to `http://localhost:5000`

## Troubleshooting

### Common Issues

**1. ModuleNotFoundError: No module named 'cv2'**
```bash
pip install opencv-python
```

**2. ModuleNotFoundError: No module named 'ultralytics'**
```bash
pip install ultralytics
```

**3. YOLO model download fails**
- Check internet connection
- Try running: `python -c "from ultralytics import YOLO; YOLO('yolov8n.pt')"`

**4. Gemini API errors**
- Verify your API key is correct
- Check if you have API access enabled
- Ensure .env file is in the project root

**5. Port 5000 already in use**
```bash
# Kill process using port 5000
netstat -ano | findstr :5000
taskkill /PID <PID_NUMBER> /F

# Or change port in app.py
app.run(debug=True, host='0.0.0.0', port=5001)
```

### System Requirements

**Minimum:**
- Python 3.8+
- 2GB RAM
- 1GB free disk space

**Recommended:**
- Python 3.9+
- 4GB RAM
- 2GB free disk space
- GPU (for faster AI processing)

### Performance Tips

1. **Use GPU for faster detection:**
   ```bash
   pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
   ```

2. **Optimize image size:**
   - Resize large images before processing
   - Use JPEG format for faster loading

3. **Memory optimization:**
   - Process images in batches
   - Clear model cache between detections

## Demo Mode

If you want to test without the web interface:

```bash
python demo.py
```

This will:
- Create a demo parking lot image
- Run AI detection
- Show parking spot status
- Save result images

## File Structure

```
parking/
├── app.py                 # Main Flask application
├── demo.py               # Demo script
├── run.py                # Startup script
├── test_setup.py         # Setup verification
├── requirements.txt      # Python dependencies
├── env_example.txt       # Environment template
├── README.md            # Project documentation
├── INSTALL.md           # This installation guide
└── templates/
    └── index.html       # Web interface
```

## Next Steps

After successful installation:

1. **Upload a parking lot image** to test detection
2. **Try the voice assistant** with queries like:
   - "How many spots are available?"
   - "What's the cheapest option for 2 hours?"
3. **Test the reservation system** by clicking on available spots
4. **Use the cost calculator** to find optimal parking

## Support

If you encounter issues:

1. Check the troubleshooting section above
2. Run `python test_setup.py` to diagnose problems
3. Ensure all dependencies are installed correctly
4. Verify your Gemini API key is valid

---

**Happy parking! 🚗✨**

