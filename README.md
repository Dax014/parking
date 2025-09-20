# 🚗 AI Parking Spot Detector

An intelligent parking management system that uses AI computer vision to detect available parking spots in real-time, with voice assistance and cost optimization features.

## ✨ Features

- **AI-Powered Detection**: Uses YOLOv8 to detect cars in parking lot images
- **Real-time Map**: Interactive parking map showing available, occupied, and reserved spots
- **Voice Assistant**: Ask questions about parking availability using Gemini AI
- **Cost Calculator**: Find the cheapest parking options based on duration
- **Reservation System**: Reserve parking spots with expiration timers
- **Responsive Design**: Works on desktop and mobile devices

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- Gemini API key (get one from [Google AI Studio](https://makersuite.google.com/app/apikey))

### Installation

1. **Clone the repository**
   ```bash
   git clone <your-repo-url>
   cd parking
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   ```bash
   # Copy the example file
   cp env_example.txt .env
   
   # Edit .env and add your Gemini API key
   GEMINI_API_KEY=your_actual_api_key_here
   ```

4. **Run the application**
   ```bash
   python app.py
   ```

5. **Open your browser**
   Navigate to `http://localhost:5000`

## 🎯 How to Use

### 1. Upload Parking Lot Image
- Drag and drop an image of a parking lot
- Click "Detect Cars" to analyze the image
- The AI will identify cars and update parking spot availability

### 2. View Live Parking Map
- Green spots: Available
- Red spots: Occupied  
- Orange spots: Reserved
- Click on available spots to reserve them

### 3. Use Voice Assistant
- Type your question about parking availability
- Get AI-powered responses with current status
- Ask about pricing, recommendations, or specific locations

### 4. Calculate Costs
- Enter how long you need to park
- Get a list of all available options sorted by price
- See the cheapest option highlighted

## 🛠️ Technical Details

### Backend (Flask)
- **Computer Vision**: OpenCV + YOLOv8 for car detection
- **AI Integration**: Google Gemini API for natural language processing
- **REST API**: Endpoints for detection, reservations, and queries
- **Real-time Updates**: Live parking spot status management

### Frontend (HTML/CSS/JavaScript)
- **Responsive Design**: Mobile-first approach
- **Interactive Map**: Click-to-reserve parking spots
- **Voice Interface**: Natural language queries
- **Cost Optimization**: Smart pricing recommendations

### AI Model
- **YOLOv8**: Pre-trained on COCO dataset for car detection
- **Custom Logic**: Parking spot area definition and overlap detection
- **Confidence Thresholding**: Only high-confidence detections are used

## 📱 Demo Scenarios

### Hackathon Demo
1. **Record a short video** of a parking lot with cars moving
2. **Upload images** from the video at different times
3. **Show real-time detection** as cars enter/exit spots
4. **Demonstrate voice queries** like "How many spots are free near the entrance?"
5. **Show cost optimization** for different parking durations

### Sample Queries for Voice Assistant
- "How many parking spots are available?"
- "What's the cheapest option for 3 hours?"
- "Are there any spots near the main entrance?"
- "What's the current parking situation?"

## 🔧 Customization

### Parking Spot Layout
Edit the `spot_areas` dictionary in `app.py` to match your parking lot layout:

```python
spot_areas = {
    'A1': [x1, y1, x2, y2],  # Top-left corner to bottom-right corner
    'A2': [x1, y1, x2, y2],
    # ... add more spots
}
```

### Pricing
Modify the `parking_spots` dictionary to set different prices:

```python
parking_spots = {
    'A1': {'status': 'available', 'coordinates': [100, 100], 'price': 2.50},
    # ... adjust prices as needed
}
```

## 🚀 Deployment

### Local Development
```bash
python app.py
```

### Production (using Gunicorn)
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### Docker (optional)
```dockerfile
FROM python:3.9-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is open source and available under the MIT License.

## 🎉 Hackathon Tips

- **Demo with confidence**: The AI detection works well with clear images
- **Show real-time updates**: Upload multiple images to show changing availability
- **Use voice features**: Demonstrate the natural language capabilities
- **Highlight cost savings**: Show how users can find the cheapest options
- **Mobile responsive**: Test on phones to show mobile-first design

## 🔮 Future Enhancements

- **Real-time video processing**: Live camera feed integration
- **Mobile app**: Native iOS/Android applications
- **Payment integration**: Stripe/PayPal for reservations
- **Analytics dashboard**: Parking usage statistics
- **IoT sensors**: Integration with physical parking sensors
- **Machine learning**: Custom model training on specific parking lots

---

**Built with ❤️ for smart cities and efficient parking solutions!**

