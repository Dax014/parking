from flask import Flask, request, jsonify, render_template, send_from_directory
from flask_cors import CORS
import cv2
import numpy as np
from ultralytics import YOLO
import base64
import io
from PIL import Image
import os
import json
from datetime import datetime, timedelta
import google.generativeai as genai
from dotenv import load_dotenv
import sqlite3
import hashlib
import jwt
from functools import wraps
import logging
from werkzeug.utils import secure_filename
from database import DatabaseManager, DatabaseInitializer, get_database_config

# Load environment variables
load_dotenv()

app = Flask(__name__)
CORS(app)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Create upload directory
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize YOLO model
try:
    model = YOLO('yolov8n.pt')  # nano version for speed
    YOLO_AVAILABLE = True
    print("✅ YOLO model loaded successfully")
except Exception as e:
    print(f"⚠️  YOLO model failed to load: {e}")
    print("⚠️  AI detection will use fallback simulation")
    model = None
    YOLO_AVAILABLE = False

# Configure Gemini API
api_key = os.getenv('GEMINI_API_KEY')
if api_key and api_key != 'your_gemini_api_key_here':
    genai.configure(api_key=api_key)
    GEMINI_AVAILABLE = True
else:
    GEMINI_AVAILABLE = False
    print("⚠️  Gemini API key not configured. Assistant will use fallback responses.")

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

# Database initialization
def init_db():
    """Initialize SQLite database with required tables"""
    conn = sqlite3.connect('parking.db')
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Parking lots table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS parking_lots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            location TEXT NOT NULL,
            total_spots INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active BOOLEAN DEFAULT 1
        )
    ''')
    
    # Parking spots table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS parking_spots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lot_id INTEGER,
            spot_id TEXT NOT NULL,
            x1 INTEGER,
            y1 INTEGER,
            x2 INTEGER,
            y2 INTEGER,
            price_per_hour REAL DEFAULT 2.50,
            status TEXT DEFAULT 'available',
            FOREIGN KEY (lot_id) REFERENCES parking_lots (id)
        )
    ''')
    
    # Reservations table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reservations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            spot_id INTEGER,
            reserved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP,
            status TEXT DEFAULT 'active',
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (spot_id) REFERENCES parking_spots (id)
        )
    ''')
    
    # Detection history table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS detection_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lot_id INTEGER,
            image_path TEXT,
            detections_count INTEGER,
            processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (lot_id) REFERENCES parking_lots (id)
        )
    ''')
    
    # User messages table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            message_type TEXT NOT NULL,
            message_content TEXT NOT NULL,
            response_content TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    # Contact form submissions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS contact_submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT,
            message TEXT NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    logger.info("Database initialized successfully")

# Initialize database
init_db()

# Initialize new database system
try:
    db_config = get_database_config()
    db_manager = DatabaseManager(**db_config)
    db_initializer = DatabaseInitializer(db_manager)
    db_initializer.create_tables()
    logger.info("Advanced database system initialized successfully")
except Exception as e:
    logger.error(f"Advanced database system initialization failed: {e}")
    db_manager = None

# JWT token functions
def generate_token(user_id):
    """Generate JWT token for user"""
    payload = {
        'user_id': user_id,
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    return jwt.encode(payload, app.config['SECRET_KEY'], algorithm='HS256')

def verify_token(token):
    """Verify JWT token"""
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
        return payload['user_id']
    except jwt.ExpiredSignatureError:
        return None
    except jwt.InvalidTokenError:
        return None

# Authentication decorator
def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        if token.startswith('Bearer '):
            token = token[7:]
        
        user_id = verify_token(token)
        if not user_id:
            return jsonify({'error': 'Invalid token'}), 401
        
        return f(user_id, *args, **kwargs)
    return decorated

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/features')
def features():
    return render_template('features.html')

@app.route('/demo')
def demo():
    return render_template('demo.html')

@app.route('/contact')
def contact():
    return render_template('contact.html')

@app.route('/admin')
def admin():
    return render_template('admin.html')

@app.route('/messages')
def messages():
    return render_template('messages.html')

@app.route('/api/parking-spots')
def get_parking_spots():
    """Get current parking spot status"""
    return jsonify(parking_spots)

@app.route('/api/detect-cars', methods=['POST'])
def detect_cars():
    """Process uploaded image/video and detect cars"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Read the image
        image_data = file.read()
        nparr = np.frombuffer(image_data, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        # Run YOLO detection or fallback simulation
        if YOLO_AVAILABLE:
            results = model(image)
            
            # Process results
            detections = []
            for r in results:
                boxes = r.boxes
                if boxes is not None:
                    for box in boxes:
                        # Get box coordinates
                        x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                        confidence = box.conf[0].cpu().numpy()
                        class_id = int(box.cls[0].cpu().numpy())
                        
                        # Only detect cars (class 2 in COCO dataset)
                        if class_id == 2 and confidence > 0.5:
                            detections.append({
                                'x1': int(x1),
                                'y1': int(y1),
                                'x2': int(x2),
                                'y2': int(y2),
                                'confidence': float(confidence)
                            })
        else:
            # Fallback simulation
            import random
            detections = [
                {'x1': 60, 'y1': 60, 'x2': 140, 'y2': 140, 'confidence': 0.85},
                {'x1': 210, 'y1': 210, 'x2': 290, 'y2': 290, 'confidence': 0.92}
            ]
            print("🔄 Using fallback car detection simulation")
        
        # Update parking spots based on detections
        update_parking_spots(detections, image.shape)
        
        # Draw bounding boxes on image
        for i, det in enumerate(detections):
            cv2.rectangle(image, (det['x1'], det['y1']), (det['x2'], det['y2']), (0, 255, 0), 2)
            cv2.putText(image, f'Car: {det["confidence"]:.2f}', 
                       (det['x1'], det['y1']-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            
            # Draw car center point for debugging
            car_center_x = (det['x1'] + det['x2']) // 2
            car_center_y = (det['y1'] + det['y2']) // 2
            cv2.circle(image, (car_center_x, car_center_y), 5, (255, 0, 0), -1)  # Blue center point
            cv2.putText(image, f'C{i+1}', (car_center_x + 10, car_center_y), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 0, 0), 1)
        
        # Draw parking spot boundaries for debugging (using same centered coordinates)
        height, width = image.shape[:2]
        
        # Calculate center-based positioning for visual debugging
        spot_width = int(width * 0.25)  # 25% of image width
        spot_height = int(height * 0.25)  # 25% of image height
        spacing_x = int(width * 0.05)  # 5% spacing
        spacing_y = int(height * 0.05)  # 5% spacing
        
        spot_areas = {
            'A1': [int(width*0.05), int(height*0.05), int(width*0.05 + spot_width), int(height*0.05 + spot_height)],
            'A2': [int(width*0.05 + spot_width + spacing_x), int(height*0.05), int(width*0.05 + 2*spot_width + spacing_x), int(height*0.05 + spot_height)],
            'A3': [int(width*0.05 + 2*spot_width + 2*spacing_x), int(height*0.05), int(width*0.05 + 3*spot_width + 2*spacing_x), int(height*0.05 + spot_height)],
            'B1': [int(width*0.05), int(height*0.05 + spot_height + spacing_y), int(width*0.05 + spot_width), int(height*0.05 + 2*spot_height + spacing_y)],
            'B2': [int(width*0.05 + spot_width + spacing_x), int(height*0.05 + spot_height + spacing_y), int(width*0.05 + 2*spot_width + spacing_x), int(height*0.05 + 2*spot_height + spacing_y)],
            'B3': [int(width*0.05 + 2*spot_width + 2*spacing_x), int(height*0.05 + spot_height + spacing_y), int(width*0.05 + 3*spot_width + 2*spacing_x), int(height*0.05 + 2*spot_height + spacing_y)],
            'C1': [int(width*0.05), int(height*0.05 + 2*spot_height + 2*spacing_y), int(width*0.05 + spot_width), int(height*0.05 + 3*spot_height + 2*spacing_y)],
            'C2': [int(width*0.05 + spot_width + spacing_x), int(height*0.05 + 2*spot_height + 2*spacing_y), int(width*0.05 + 2*spot_width + spacing_x), int(height*0.05 + 3*spot_height + 2*spacing_y)],
            'C3': [int(width*0.05 + 2*spot_width + 2*spacing_x), int(height*0.05 + 2*spot_height + 2*spacing_y), int(width*0.05 + 3*spot_width + 2*spacing_x), int(height*0.05 + 3*spot_height + 2*spacing_y)]
        }
        
        for spot_id, (x1, y1, x2, y2) in spot_areas.items():
            # Get spot status
            status = parking_spots[spot_id]['status']
            color = (0, 255, 0) if status == 'available' else (0, 0, 255) if status == 'occupied' else (0, 165, 255)
            
            # Draw spot boundary
            cv2.rectangle(image, (x1, y1), (x2, y2), color, 2)
            cv2.putText(image, spot_id, (x1, y1-5), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
        
        # Add mode indicator
        mode_text = "AI Detection" if YOLO_AVAILABLE else "Simulation Mode"
        cv2.putText(image, mode_text, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        # Convert image back to base64 for frontend
        _, buffer = cv2.imencode('.jpg', image)
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        
        return jsonify({
            'detections': detections,
            'processed_image': img_base64,
            'parking_spots': parking_spots,
            'mode': 'AI Detection' if YOLO_AVAILABLE else 'Simulation Mode'
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def update_parking_spots(detections, image_shape):
    """Update parking spot status based on car detections"""
    height, width = image_shape[:2]
    
    # Define parking spot areas centered on image with better proportions
    # Calculate center-based positioning for more accurate detection
    center_x = width // 2
    center_y = height // 2
    
    # Define spot size as percentage of image dimensions
    spot_width = int(width * 0.25)  # 25% of image width
    spot_height = int(height * 0.25)  # 25% of image height
    
    # Calculate spacing between spots
    spacing_x = int(width * 0.05)  # 5% spacing
    spacing_y = int(height * 0.05)  # 5% spacing
    
    # Define parking spot areas with better centering
    spot_areas = {
        'A1': [int(width*0.05), int(height*0.05), int(width*0.05 + spot_width), int(height*0.05 + spot_height)],
        'A2': [int(width*0.05 + spot_width + spacing_x), int(height*0.05), int(width*0.05 + 2*spot_width + spacing_x), int(height*0.05 + spot_height)],
        'A3': [int(width*0.05 + 2*spot_width + 2*spacing_x), int(height*0.05), int(width*0.05 + 3*spot_width + 2*spacing_x), int(height*0.05 + spot_height)],
        'B1': [int(width*0.05), int(height*0.05 + spot_height + spacing_y), int(width*0.05 + spot_width), int(height*0.05 + 2*spot_height + spacing_y)],
        'B2': [int(width*0.05 + spot_width + spacing_x), int(height*0.05 + spot_height + spacing_y), int(width*0.05 + 2*spot_width + spacing_x), int(height*0.05 + 2*spot_height + spacing_y)],
        'B3': [int(width*0.05 + 2*spot_width + 2*spacing_x), int(height*0.05 + spot_height + spacing_y), int(width*0.05 + 3*spot_width + 2*spacing_x), int(height*0.05 + 2*spot_height + spacing_y)],
        'C1': [int(width*0.05), int(height*0.05 + 2*spot_height + 2*spacing_y), int(width*0.05 + spot_width), int(height*0.05 + 3*spot_height + 2*spacing_y)],
        'C2': [int(width*0.05 + spot_width + spacing_x), int(height*0.05 + 2*spot_height + 2*spacing_y), int(width*0.05 + 2*spot_width + spacing_x), int(height*0.05 + 3*spot_height + 2*spacing_y)],
        'C3': [int(width*0.05 + 2*spot_width + 2*spacing_x), int(height*0.05 + 2*spot_height + 2*spacing_y), int(width*0.05 + 3*spot_width + 2*spacing_x), int(height*0.05 + 3*spot_height + 2*spacing_y)]
    }
    
    # Reset all spots to available
    for spot_id in parking_spots:
        parking_spots[spot_id]['status'] = 'available'
    
    # Debug: Print detection info
    print(f"🔍 Processing {len(detections)} detections for image size {width}x{height}")
    
    # Check if any detections overlap with parking spots
    for i, detection in enumerate(detections):
        car_x1, car_y1, car_x2, car_y2 = detection['x1'], detection['y1'], detection['x2'], detection['y2']
        
        # Calculate car center point for more accurate detection
        car_center_x = (car_x1 + car_x2) // 2
        car_center_y = (car_y1 + car_y2) // 2
        
        print(f"  Car {i+1}: ({car_x1}, {car_y1}) to ({car_x2}, {car_y2}) - Center: ({car_center_x}, {car_center_y})")
        
        for spot_id, (spot_x1, spot_y1, spot_x2, spot_y2) in spot_areas.items():
            # Check if car center is within parking spot (more accurate than overlap)
            center_in_spot = (spot_x1 <= car_center_x <= spot_x2 and spot_y1 <= car_center_y <= spot_y2)
            
            # Also check for significant overlap as backup
            overlap = (car_x1 < spot_x2 and car_x2 > spot_x1 and 
                      car_y1 < spot_y2 and car_y2 > spot_y1)
            
            # Calculate overlap percentage for better decision making
            if overlap:
                overlap_area = max(0, min(car_x2, spot_x2) - max(car_x1, spot_x1)) * max(0, min(car_y2, spot_y2) - max(car_y1, spot_y1))
                car_area = (car_x2 - car_x1) * (car_y2 - car_y1)
                spot_area = (spot_x2 - spot_x1) * (spot_y2 - spot_y1)
                overlap_percentage = (overlap_area / min(car_area, spot_area)) * 100
            else:
                overlap_percentage = 0
            
            # Use center point detection or significant overlap (>30%)
            if center_in_spot or overlap_percentage > 30:
                print(f"    ✅ Car {i+1} detected in spot {spot_id} ({spot_x1},{spot_y1}) to ({spot_x2},{spot_y2})")
                print(f"       Center in spot: {center_in_spot}, Overlap: {overlap_percentage:.1f}%")
                parking_spots[spot_id]['status'] = 'occupied'
            else:
                print(f"    ❌ Car {i+1} not in spot {spot_id} (overlap: {overlap_percentage:.1f}%)")
    
    # Print final status
    available_count = sum(1 for spot in parking_spots.values() if spot['status'] == 'available')
    occupied_count = sum(1 for spot in parking_spots.values() if spot['status'] == 'occupied')
    print(f"📊 Final status: {available_count} available, {occupied_count} occupied")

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

@app.route('/api/query', methods=['POST'])
def query():
    """Process queries using Gemini AI or fallback responses"""
    try:
        data = request.get_json()
        query = data.get('query', '')
        user_id = data.get('user_id')  # Optional user ID for message tracking
        
        if not query:
            return jsonify({'error': 'No query provided'}), 400
        
        # Create context about parking spots
        available_spots = [spot for spot, info in parking_spots.items() if info['status'] == 'available']
        occupied_spots = [spot for spot, info in parking_spots.items() if info['status'] == 'occupied']
        
        if GEMINI_AVAILABLE:
            try:
                # Use Gemini to process the query
                model_gemini = genai.GenerativeModel('gemini-pro')
                
                context = f"""
                Current parking status:
                - Available spots: {', '.join(available_spots)} ({len(available_spots)} total)
                - Occupied spots: {', '.join(occupied_spots)} ({len(occupied_spots)} total)
                
                Spot prices:
                - A1, A2, A3: $2.50/hour
                - B1, B2, B3: $3.00/hour  
                - C1, C2, C3: $2.00/hour
                
                User query: {query}
                
                Please provide a helpful response about parking availability, pricing, or recommendations.
                """
                
                response = model_gemini.generate_content(context)
                ai_response = response.text
            except Exception as e:
                print(f"Gemini API error: {e}")
                ai_response = None
        else:
            ai_response = None
        
        # Fallback response if Gemini is not available or fails
        if not ai_response:
            responses = [
                f"Currently there are {len(available_spots)} available parking spots: {', '.join(available_spots)}",
                f"Parking availability: {len(available_spots)} free spots out of {len(parking_spots)} total",
                f"Available spots: {', '.join(available_spots)}. Prices range from $2.00 to $3.00 per hour.",
                f"Parking status: {len(available_spots)} available, {len(occupied_spots)} occupied"
            ]
            
            import random
            ai_response = random.choice(responses)
        
        # Save user message to database
        if user_id:
            try:
                conn = sqlite3.connect('parking.db')
                cursor = conn.cursor()
                cursor.execute(
                    'INSERT INTO user_messages (user_id, message_type, message_content, response_content) VALUES (?, ?, ?, ?)',
                    (user_id, 'voice_query', query, ai_response)
                )
                conn.commit()
                conn.close()
                logger.info(f"Saved voice query from user {user_id}")
            except Exception as e:
                logger.error(f"Error saving voice query: {e}")
        
        return jsonify({
            'response': ai_response,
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

# New API Endpoints for Enhanced Backend

@app.route('/api/auth/register', methods=['POST'])
def register():
    """Register a new user"""
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        password = data.get('password')
        
        if not all([username, email, password]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        # Hash password
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        try:
            cursor.execute(
                'INSERT INTO users (username, email, password_hash) VALUES (?, ?, ?)',
                (username, email, password_hash)
            )
            user_id = cursor.lastrowid
            conn.commit()
            
            token = generate_token(user_id)
            return jsonify({
                'message': 'User registered successfully',
                'token': token,
                'user_id': user_id
            })
        except sqlite3.IntegrityError:
            return jsonify({'error': 'Username or email already exists'}), 400
        finally:
            conn.close()
            
    except Exception as e:
        logger.error(f"Registration error: {e}")
        return jsonify({'error': 'Registration failed'}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    """Login user"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not all([username, password]):
            return jsonify({'error': 'Missing credentials'}), 400
        
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        cursor.execute(
            'SELECT id, username, email FROM users WHERE username = ? AND password_hash = ? AND is_active = 1',
            (username, password_hash)
        )
        user = cursor.fetchone()
        conn.close()
        
        if user:
            token = generate_token(user[0])
            return jsonify({
                'message': 'Login successful',
                'token': token,
                'user': {
                    'id': user[0],
                    'username': user[1],
                    'email': user[2]
                }
            })
        else:
            return jsonify({'error': 'Invalid credentials'}), 401
            
    except Exception as e:
        logger.error(f"Login error: {e}")
        return jsonify({'error': 'Login failed'}), 500

@app.route('/api/parking-lots', methods=['GET'])
def get_parking_lots():
    """Get all parking lots"""
    try:
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM parking_lots WHERE is_active = 1')
        lots = cursor.fetchall()
        conn.close()
        
        lots_data = []
        for lot in lots:
            lots_data.append({
                'id': lot[0],
                'name': lot[1],
                'location': lot[2],
                'total_spots': lot[3],
                'created_at': lot[4]
            })
        
        return jsonify(lots_data)
    except Exception as e:
        logger.error(f"Error fetching parking lots: {e}")
        return jsonify({'error': 'Failed to fetch parking lots'}), 500

@app.route('/api/parking-lots', methods=['POST'])
@token_required
def create_parking_lot(user_id):
    """Create a new parking lot"""
    try:
        data = request.get_json()
        name = data.get('name')
        location = data.get('location')
        total_spots = data.get('total_spots')
        
        if not all([name, location, total_spots]):
            return jsonify({'error': 'Missing required fields'}), 400
        
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        cursor.execute(
            'INSERT INTO parking_lots (name, location, total_spots) VALUES (?, ?, ?)',
            (name, location, total_spots)
        )
        lot_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return jsonify({
            'message': 'Parking lot created successfully',
            'lot_id': lot_id
        })
    except Exception as e:
        logger.error(f"Error creating parking lot: {e}")
        return jsonify({'error': 'Failed to create parking lot'}), 500

@app.route('/api/analytics', methods=['GET'])
@token_required
def get_analytics(user_id):
    """Get parking analytics"""
    try:
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        # Get total reservations
        cursor.execute('SELECT COUNT(*) FROM reservations WHERE status = "active"')
        active_reservations = cursor.fetchone()[0]
        
        # Get total detections today
        cursor.execute('''
            SELECT COUNT(*) FROM detection_history 
            WHERE DATE(processed_at) = DATE('now')
        ''')
        today_detections = cursor.fetchone()[0]
        
        # Get average detection count
        cursor.execute('SELECT AVG(detections_count) FROM detection_history')
        avg_detections = cursor.fetchone()[0] or 0
        
        # Get parking lot statistics
        cursor.execute('''
            SELECT pl.name, COUNT(ps.id) as total_spots,
                   SUM(CASE WHEN ps.status = 'available' THEN 1 ELSE 0 END) as available_spots
            FROM parking_lots pl
            LEFT JOIN parking_spots ps ON pl.id = ps.lot_id
            WHERE pl.is_active = 1
            GROUP BY pl.id, pl.name
        ''')
        lot_stats = cursor.fetchall()
        
        conn.close()
        
        return jsonify({
            'active_reservations': active_reservations,
            'today_detections': today_detections,
            'average_detections': round(avg_detections, 2),
            'parking_lots': [
                {
                    'name': lot[0],
                    'total_spots': lot[1],
                    'available_spots': lot[2]
                }
                for lot in lot_stats
            ]
        })
    except Exception as e:
        logger.error(f"Error fetching analytics: {e}")
        return jsonify({'error': 'Failed to fetch analytics'}), 500

@app.route('/api/detection-history', methods=['GET'])
@token_required
def get_detection_history(user_id):
    """Get detection history"""
    try:
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT dh.id, pl.name, dh.image_path, dh.detections_count, dh.processed_at
            FROM detection_history dh
            JOIN parking_lots pl ON dh.lot_id = pl.id
            ORDER BY dh.processed_at DESC
            LIMIT 50
        ''')
        history = cursor.fetchall()
        conn.close()
        
        history_data = []
        for record in history:
            history_data.append({
                'id': record[0],
                'lot_name': record[1],
                'image_path': record[2],
                'detections_count': record[3],
                'processed_at': record[4]
            })
        
        return jsonify(history_data)
    except Exception as e:
        logger.error(f"Error fetching detection history: {e}")
        return jsonify({'error': 'Failed to fetch detection history'}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'yolo_available': YOLO_AVAILABLE,
        'gemini_available': GEMINI_AVAILABLE
    })

# Message Management Endpoints

@app.route('/api/messages', methods=['POST'])
def save_message():
    """Save a user message (no authentication required for demo)"""
    try:
        data = request.get_json()
        user_id = data.get('user_id', 'anonymous')
        message_type = data.get('message_type', 'general')
        message_content = data.get('message_content', '')
        
        if not message_content:
            return jsonify({'error': 'Message content is required'}), 400
        
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        # If user_id is not a number, treat as anonymous
        try:
            user_id_int = int(user_id) if user_id != 'anonymous' else None
        except ValueError:
            user_id_int = None
        
        cursor.execute(
            'INSERT INTO user_messages (user_id, message_type, message_content) VALUES (?, ?, ?)',
            (user_id_int, message_type, message_content)
        )
        message_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Saved message from user {user_id}: {message_content[:50]}...")
        
        return jsonify({
            'message': 'Message saved successfully',
            'message_id': message_id
        })
        
    except Exception as e:
        logger.error(f"Error saving message: {e}")
        return jsonify({'error': 'Failed to save message'}), 500

@app.route('/api/messages', methods=['GET'])
@token_required
def get_user_messages(user_id):
    """Get messages for authenticated user"""
    try:
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, message_type, message_content, response_content, created_at
            FROM user_messages 
            WHERE user_id = ? 
            ORDER BY created_at DESC
            LIMIT 100
        ''', (user_id,))
        
        messages = cursor.fetchall()
        conn.close()
        
        messages_data = []
        for msg in messages:
            messages_data.append({
                'id': msg[0],
                'message_type': msg[1],
                'message_content': msg[2],
                'response_content': msg[3],
                'created_at': msg[4]
            })
        
        return jsonify(messages_data)
        
    except Exception as e:
        logger.error(f"Error fetching messages: {e}")
        return jsonify({'error': 'Failed to fetch messages'}), 500

@app.route('/api/contact', methods=['POST'])
def submit_contact_form():
    """Submit contact form"""
    try:
        data = request.get_json()
        name = data.get('name', '')
        email = data.get('email', '')
        subject = data.get('subject', '')
        message = data.get('message', '')
        
        if not all([name, email, message]):
            return jsonify({'error': 'Name, email, and message are required'}), 400
        
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        cursor.execute(
            'INSERT INTO contact_submissions (name, email, subject, message) VALUES (?, ?, ?, ?)',
            (name, email, subject, message)
        )
        submission_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        logger.info(f"Contact form submitted by {name} ({email})")
        
        return jsonify({
            'message': 'Contact form submitted successfully',
            'submission_id': submission_id
        })
        
    except Exception as e:
        logger.error(f"Error submitting contact form: {e}")
        return jsonify({'error': 'Failed to submit contact form'}), 500

@app.route('/api/contact-submissions', methods=['GET'])
@token_required
def get_contact_submissions(user_id):
    """Get contact form submissions (admin only)"""
    try:
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, email, subject, message, status, created_at
            FROM contact_submissions 
            ORDER BY created_at DESC
            LIMIT 50
        ''')
        
        submissions = cursor.fetchall()
        conn.close()
        
        submissions_data = []
        for sub in submissions:
            submissions_data.append({
                'id': sub[0],
                'name': sub[1],
                'email': sub[2],
                'subject': sub[3],
                'message': sub[4],
                'status': sub[5],
                'created_at': sub[6]
            })
        
        return jsonify(submissions_data)
        
    except Exception as e:
        logger.error(f"Error fetching contact submissions: {e}")
        return jsonify({'error': 'Failed to fetch contact submissions'}), 500

@app.route('/api/contact-submissions/demo', methods=['GET'])
def get_demo_contact_submissions():
    """Get contact form submissions for demo purposes (no authentication required)"""
    try:
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, email, subject, message, status, created_at
            FROM contact_submissions 
            ORDER BY created_at DESC
            LIMIT 50
        ''')
        
        submissions = cursor.fetchall()
        conn.close()
        
        submissions_data = []
        for sub in submissions:
            submissions_data.append({
                'id': sub[0],
                'name': sub[1],
                'email': sub[2],
                'subject': sub[3],
                'message': sub[4],
                'status': sub[5],
                'created_at': sub[6]
            })
        
        return jsonify(submissions_data)
        
    except Exception as e:
        logger.error(f"Error fetching demo contact submissions: {e}")
        return jsonify({'error': 'Failed to fetch contact submissions'}), 500

@app.route('/api/messages/demo', methods=['GET'])
def get_demo_messages():
    """Get all messages for demo purposes (no authentication required)"""
    try:
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, user_id, message_type, message_content, response_content, created_at
            FROM user_messages 
            ORDER BY created_at DESC
            LIMIT 50
        ''')
        
        messages = cursor.fetchall()
        conn.close()
        
        messages_data = []
        for msg in messages:
            messages_data.append({
                'id': msg[0],
                'user_id': msg[1],
                'message_type': msg[2],
                'message_content': msg[3],
                'response_content': msg[4],
                'created_at': msg[5]
            })
        
        return jsonify(messages_data)
        
    except Exception as e:
        logger.error(f"Error fetching demo messages: {e}")
        return jsonify({'error': 'Failed to fetch messages'}), 500

@app.route('/api/messages/stats', methods=['GET'])
@token_required
def get_message_stats(user_id):
    """Get message statistics"""
    try:
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        # Total messages
        cursor.execute('SELECT COUNT(*) FROM user_messages WHERE user_id = ?', (user_id,))
        total_messages = cursor.fetchone()[0]
        
        # Messages by type
        cursor.execute('''
            SELECT message_type, COUNT(*) 
            FROM user_messages 
            WHERE user_id = ? 
            GROUP BY message_type
        ''', (user_id,))
        messages_by_type = dict(cursor.fetchall())
        
        # Recent messages (last 7 days)
        cursor.execute('''
            SELECT COUNT(*) 
            FROM user_messages 
            WHERE user_id = ? AND created_at >= datetime('now', '-7 days')
        ''', (user_id,))
        recent_messages = cursor.fetchone()[0]
        
        conn.close()
        
        return jsonify({
            'total_messages': total_messages,
            'messages_by_type': messages_by_type,
            'recent_messages': recent_messages
        })
        
    except Exception as e:
        logger.error(f"Error fetching message stats: {e}")
        return jsonify({'error': 'Failed to fetch message statistics'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

