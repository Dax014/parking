from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import os
import json
from datetime import datetime
import base64
import io
from PIL import Image
import numpy as np

app = Flask(__name__)
CORS(app)

# In-memory storage for demo purposes
parking_spots = {
    'A1': {'status': 'available', 'coordinates': [100, 100], 'price': 2.50},
    'A2': {'status': 'occupied', 'coordinates': [200, 100], 'price': 2.50},
    'A3': {'status': 'available', 'coordinates': [300, 100], 'price': 2.50},
    'B1': {'status': 'occupied', 'coordinates': [100, 200], 'price': 3.00},
    'B2': {'status': 'available', 'coordinates': [200, 200], 'price': 3.00},
    'B3': {'status': 'available', 'coordinates': [300, 200], 'price': 3.00},
    'C1': {'status': 'occupied', 'coordinates': [100, 300], 'price': 2.00},
    'C2': {'status': 'occupied', 'coordinates': [200, 300], 'price': 2.00},
    'C3': {'status': 'available', 'coordinates': [300, 300], 'price': 2.00}
}

reservations = {}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/parking-spots')
def get_parking_spots():
    """Get current parking spot status"""
    return jsonify(parking_spots)

@app.route('/api/detect-cars', methods=['POST'])
def detect_cars():
    """Simulate car detection for demo purposes"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Simulate AI detection - randomly change some spots
        import random
        spots_to_change = random.sample(list(parking_spots.keys()), random.randint(1, 3))
        
        for spot_id in spots_to_change:
            if parking_spots[spot_id]['status'] == 'available':
                parking_spots[spot_id]['status'] = 'occupied'
            else:
                parking_spots[spot_id]['status'] = 'available'
        
        # Simulate detections
        detections = [
            {'x1': 60, 'y1': 60, 'x2': 140, 'y2': 140, 'confidence': 0.85},
            {'x1': 210, 'y1': 210, 'x2': 290, 'y2': 290, 'confidence': 0.92}
        ]
        
        # Create a simple demo image
        img = np.ones((400, 600, 3), dtype=np.uint8) * 255
        img_pil = Image.fromarray(img)
        
        # Draw parking spaces using PIL
        from PIL import ImageDraw
        draw = ImageDraw.Draw(img_pil)
        
        # Draw parking spaces
        draw.rectangle([50, 50, 150, 150], outline=(200, 200, 200), width=2)  # A1
        draw.rectangle([200, 50, 300, 150], outline=(200, 200, 200), width=2)  # A2
        draw.rectangle([350, 50, 450, 150], outline=(200, 200, 200), width=2)  # A3
        
        draw.rectangle([50, 200, 150, 300], outline=(200, 200, 200), width=2)  # B1
        draw.rectangle([200, 200, 300, 300], outline=(200, 200, 200), width=2)  # B2
        draw.rectangle([350, 200, 450, 300], outline=(200, 200, 200), width=2)  # B3
        
        # Draw cars based on current status
        for spot_id, info in parking_spots.items():
            if info['status'] == 'occupied':
                x, y = info['coordinates']
                draw.rectangle([x-50, y-50, x+50, y+50], fill=(255, 0, 0))  # Red cars
        
        # Convert to base64
        buffer = io.BytesIO()
        img_pil.save(buffer, format='JPEG')
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')
        
        return jsonify({
            'detections': detections,
            'processed_image': img_base64,
            'parking_spots': parking_spots,
            'message': 'Demo mode: Simulated AI detection'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/reserve', methods=['POST'])
def reserve_spot():
    """Reserve a parking spot"""
    data = request.get_json()
    spot_id = data.get('spot_id')
    user_id = data.get('user_id', 'demo_user')
    
    if spot_id not in parking_spots:
        return jsonify({'error': 'Invalid spot ID'}), 400
    
    if parking_spots[spot_id]['status'] != 'available':
        return jsonify({'error': 'Spot not available'}), 400
    
    # Reserve the spot
    parking_spots[spot_id]['status'] = 'reserved'
    reservations[spot_id] = {
        'user_id': user_id,
        'reserved_at': datetime.now().isoformat(),
        'expires_at': (datetime.now().timestamp() + 1800)  # 30 minutes
    }
    
    return jsonify({'message': f'Spot {spot_id} reserved successfully'})

@app.route('/api/voice-query', methods=['POST'])
def voice_query():
    """Simulate voice assistant responses"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        
        if not query:
            return jsonify({'error': 'No query provided'}), 400
        
        # Simulate AI response
        available_spots = [spot for spot, info in parking_spots.items() if info['status'] == 'available']
        occupied_spots = [spot for spot, info in parking_spots.items() if info['status'] == 'occupied']
        
        responses = [
            f"Currently there are {len(available_spots)} available parking spots: {', '.join(available_spots)}",
            f"Parking availability: {len(available_spots)} free spots out of {len(parking_spots)} total",
            f"Available spots: {', '.join(available_spots)}. Prices range from $2.00 to $3.00 per hour.",
            f"Parking status: {len(available_spots)} available, {len(occupied_spots)} occupied"
        ]
        
        import random
        response = random.choice(responses)
        
        return jsonify({
            'response': response,
            'available_spots': available_spots,
            'total_available': len(available_spots)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/cost-calculator', methods=['POST'])
def cost_calculator():
    """Calculate parking costs and suggest cheapest options"""
    data = request.get_json()
    duration = data.get('duration', 1)  # hours
    
    # Calculate costs for each available spot
    costs = []
    for spot_id, info in parking_spots.items():
        if info['status'] == 'available':
            total_cost = info['price'] * duration
            costs.append({
                'spot_id': spot_id,
                'price_per_hour': info['price'],
                'total_cost': total_cost,
                'coordinates': info['coordinates']
            })
    
    # Sort by total cost
    costs.sort(key=lambda x: x['total_cost'])
    
    return jsonify({
        'duration_hours': duration,
        'options': costs,
        'cheapest': costs[0] if costs else None
    })

if __name__ == '__main__':
    print("🚗 AI Parking Spot Detector - Demo Mode")
    print("=" * 50)
    print("📍 Web interface: http://localhost:5000")
    print("⚠️  Running in demo mode (simulated AI detection)")
    print("🛑 Press Ctrl+C to stop")
    print("-" * 50)
    
    app.run(debug=True, host='0.0.0.0', port=5000)
