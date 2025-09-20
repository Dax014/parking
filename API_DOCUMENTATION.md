# 🚗 AI Parking Spot Detector - API Documentation

## Overview
This document describes all the API endpoints available in the AI Parking Spot Detector backend.

## Base URL
```
http://localhost:5000
```

## Authentication
Some endpoints require JWT authentication. Include the token in the Authorization header:
```
Authorization: Bearer <your-jwt-token>
```

---

## 🔐 Authentication Endpoints

### Register User
**POST** `/api/auth/register`

Register a new user account.

**Request Body:**
```json
{
    "username": "john_doe",
    "email": "john@example.com",
    "password": "secure_password"
}
```

**Response:**
```json
{
    "message": "User registered successfully",
    "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user_id": 1
}
```

### Login User
**POST** `/api/auth/login`

Authenticate user and get JWT token.

**Request Body:**
```json
{
    "username": "john_doe",
    "password": "secure_password"
}
```

**Response:**
```json
{
    "message": "Login successful",
    "token": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "user": {
        "id": 1,
        "username": "john_doe",
        "email": "john@example.com"
    }
}
```

---

## 🅿️ Parking Management Endpoints

### Get Parking Spots
**GET** `/api/parking-spots`

Get current status of all parking spots.

**Response:**
```json
{
    "A1": {
        "status": "available",
        "coordinates": [100, 100],
        "price": 2.50
    },
    "A2": {
        "status": "occupied",
        "coordinates": [200, 100],
        "price": 2.50
    }
}
```

### Reserve Parking Spot
**POST** `/api/reserve`

Reserve a parking spot.

**Request Body:**
```json
{
    "spot_id": "A1",
    "user_id": "demo_user"
}
```

**Response:**
```json
{
    "message": "Spot A1 reserved successfully"
}
```

### Get Parking Lots
**GET** `/api/parking-lots`

Get all parking lots (no authentication required).

**Response:**
```json
[
    {
        "id": 1,
        "name": "Downtown Mall",
        "location": "123 Main St",
        "total_spots": 50,
        "created_at": "2024-01-01T00:00:00"
    }
]
```

### Create Parking Lot
**POST** `/api/parking-lots`

Create a new parking lot (requires authentication).

**Headers:**
```
Authorization: Bearer <token>
```

**Request Body:**
```json
{
    "name": "Shopping Center",
    "location": "456 Oak Ave",
    "total_spots": 100
}
```

**Response:**
```json
{
    "message": "Parking lot created successfully",
    "lot_id": 2
}
```

---

## 🤖 AI Detection Endpoints

### Detect Cars
**POST** `/api/detect-cars`

Upload image and detect cars using AI.

**Request:** Multipart form data
- `file`: Image file (JPG, PNG, etc.)

**Response:**
```json
{
    "detections": [
        {
            "x1": 100,
            "y1": 100,
            "x2": 200,
            "y2": 200,
            "confidence": 0.85
        }
    ],
    "processed_image": "base64_encoded_image",
    "parking_spots": {
        "A1": {"status": "occupied", "coordinates": [100, 100], "price": 2.50}
    },
    "mode": "AI Detection"
}
```

---

## 🎤 Voice Assistant Endpoints

### Voice Query
**POST** `/api/voice-query`

Process natural language queries about parking.

**Request Body:**
```json
{
    "query": "How many spots are available?"
}
```

**Response:**
```json
{
    "response": "Currently there are 5 available parking spots: A1, A3, B2, B3, C3",
    "available_spots": ["A1", "A3", "B2", "B3", "C3"],
    "total_available": 5
}
```

---

## 💰 Cost Calculator Endpoints

### Calculate Parking Costs
**POST** `/api/cost-calculator`

Calculate parking costs for different durations.

**Request Body:**
```json
{
    "duration": 3
}
```

**Response:**
```json
{
    "duration_hours": 3,
    "options": [
        {
            "spot_id": "C3",
            "price_per_hour": 2.0,
            "total_cost": 6.0,
            "coordinates": [300, 300]
        }
    ],
    "cheapest": {
        "spot_id": "C3",
        "price_per_hour": 2.0,
        "total_cost": 6.0,
        "coordinates": [300, 300]
    }
}
```

---

## 📊 Analytics Endpoints

### Get Analytics
**GET** `/api/analytics`

Get parking analytics and statistics (requires authentication).

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
{
    "active_reservations": 5,
    "today_detections": 25,
    "average_detections": 12.5,
    "parking_lots": [
        {
            "name": "Downtown Mall",
            "total_spots": 50,
            "available_spots": 45
        }
    ]
}
```

### Get Detection History
**GET** `/api/detection-history`

Get history of AI detections (requires authentication).

**Headers:**
```
Authorization: Bearer <token>
```

**Response:**
```json
[
    {
        "id": 1,
        "lot_name": "Downtown Mall",
        "image_path": "/uploads/image1.jpg",
        "detections_count": 3,
        "processed_at": "2024-01-01T10:30:00"
    }
]
```

---

## 🔧 System Endpoints

### Health Check
**GET** `/api/health`

Check system health and status.

**Response:**
```json
{
    "status": "healthy",
    "timestamp": "2024-01-01T10:30:00",
    "yolo_available": true,
    "gemini_available": true
}
```

---

## 🚨 Error Responses

All endpoints may return error responses in the following format:

```json
{
    "error": "Error message description"
}
```

**Common HTTP Status Codes:**
- `200` - Success
- `400` - Bad Request (missing/invalid data)
- `401` - Unauthorized (invalid/missing token)
- `404` - Not Found
- `500` - Internal Server Error

---

## 📝 Example Usage

### Using curl to test APIs:

```bash
# Register a user
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "email": "test@example.com", "password": "password123"}'

# Login
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "testuser", "password": "password123"}'

# Get parking spots
curl http://localhost:5000/api/parking-spots

# Calculate costs
curl -X POST http://localhost:5000/api/cost-calculator \
  -H "Content-Type: application/json" \
  -d '{"duration": 2}'

# Health check
curl http://localhost:5000/api/health
```

### Using JavaScript fetch:

```javascript
// Register user
const registerResponse = await fetch('/api/auth/register', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        username: 'testuser',
        email: 'test@example.com',
        password: 'password123'
    })
});
const registerData = await registerResponse.json();

// Use token for authenticated requests
const analyticsResponse = await fetch('/api/analytics', {
    headers: { 'Authorization': `Bearer ${registerData.token}` }
});
const analyticsData = await analyticsResponse.json();
```

---

## 🗄️ Database Schema

The backend uses SQLite with the following tables:

- **users**: User accounts and authentication
- **parking_lots**: Parking lot information
- **parking_spots**: Individual parking spot data
- **reservations**: Spot reservations and bookings
- **detection_history**: AI detection logs and analytics

---

## 🔒 Security Features

- JWT token authentication
- Password hashing with SHA-256
- Input validation and sanitization
- CORS enabled for cross-origin requests
- File upload size limits
- SQL injection prevention with parameterized queries

---

**Built with ❤️ for smart parking solutions!**
