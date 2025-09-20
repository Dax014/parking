#!/usr/bin/env python3
"""
Demo script for AI Parking Spot Detector
This script demonstrates the core functionality without the web interface
"""

import cv2
import numpy as np
from ultralytics import YOLO
import os
import json

def create_demo_parking_lot():
    """Create a demo parking lot image with cars"""
    # Create a white background (parking lot)
    img = np.ones((400, 600, 3), dtype=np.uint8) * 255
    
    # Draw parking spaces
    cv2.rectangle(img, (50, 50), (150, 150), (200, 200, 200), 2)  # A1
    cv2.rectangle(img, (200, 50), (300, 150), (200, 200, 200), 2)  # A2
    cv2.rectangle(img, (350, 50), (450, 150), (200, 200, 200), 2)  # A3
    
    cv2.rectangle(img, (50, 200), (150, 300), (200, 200, 200), 2)  # B1
    cv2.rectangle(img, (200, 200), (300, 300), (200, 200, 200), 2)  # B2
    cv2.rectangle(img, (350, 200), (450, 300), (200, 200, 200), 2)  # B3
    
    # Draw some cars (rectangles)
    cv2.rectangle(img, (60, 60), (140, 140), (0, 0, 255), -1)  # Car in A1
    cv2.rectangle(img, (210, 210), (290, 290), (0, 0, 255), -1)  # Car in B2
    
    # Add labels
    cv2.putText(img, "A1", (100, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    cv2.putText(img, "A2", (250, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    cv2.putText(img, "A3", (400, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    cv2.putText(img, "B1", (100, 190), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    cv2.putText(img, "B2", (250, 190), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    cv2.putText(img, "B3", (400, 190), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 0), 2)
    
    return img

def detect_cars_demo():
    """Demonstrate car detection on demo parking lot"""
    print("🚗 AI Parking Spot Detector - Demo")
    print("=" * 40)
    
    # Load YOLO model
    print("Loading YOLO model...")
    model = YOLO('yolov8n.pt')
    
    # Create demo parking lot
    print("Creating demo parking lot...")
    img = create_demo_parking_lot()
    
    # Save demo image
    cv2.imwrite('demo_parking_lot.jpg', img)
    print("Demo image saved as 'demo_parking_lot.jpg'")
    
    # Run detection
    print("Running car detection...")
    results = model(img)
    
    # Process results
    detections = []
    for r in results:
        boxes = r.boxes
        if boxes is not None:
            for box in boxes:
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                confidence = box.conf[0].cpu().numpy()
                class_id = int(box.cls[0].cpu().numpy())
                
                # Only detect cars (class 2 in COCO dataset)
                if class_id == 2 and confidence > 0.5:
                    detections.append({
                        'x1': int(x1), 'y1': int(y1),
                        'x2': int(x2), 'y2': int(y2),
                        'confidence': float(confidence)
                    })
    
    print(f"Found {len(detections)} cars")
    
    # Draw bounding boxes
    for det in detections:
        cv2.rectangle(img, (det['x1'], det['y1']), (det['x2'], det['y2']), (0, 255, 0), 2)
        cv2.putText(img, f'Car: {det["confidence"]:.2f}', 
                   (det['x1'], det['y1']-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    
    # Determine parking spot status
    spot_areas = {
        'A1': [50, 50, 150, 150],
        'A2': [200, 50, 300, 150],
        'A3': [350, 50, 450, 150],
        'B1': [50, 200, 150, 300],
        'B2': [200, 200, 300, 300],
        'B3': [350, 200, 450, 300]
    }
    
    spot_status = {}
    for spot_id, (spot_x1, spot_y1, spot_x2, spot_y2) in spot_areas.items():
        spot_status[spot_id] = 'available'
        
        for det in detections:
            car_x1, car_y1, car_x2, car_y2 = det['x1'], det['y1'], det['x2'], det['y2']
            
            # Check if car overlaps with parking spot
            if (car_x1 < spot_x2 and car_x2 > spot_x1 and 
                car_y1 < spot_y2 and car_y2 > spot_y1):
                spot_status[spot_id] = 'occupied'
                break
    
    # Display results
    print("\n📊 Parking Spot Status:")
    print("-" * 25)
    for spot_id, status in spot_status.items():
        status_emoji = "🔴" if status == "occupied" else "🟢"
        print(f"{spot_id}: {status_emoji} {status.upper()}")
    
    # Save result image
    cv2.imwrite('demo_detection_result.jpg', img)
    print(f"\nDetection result saved as 'demo_detection_result.jpg'")
    
    # Show statistics
    available = sum(1 for status in spot_status.values() if status == 'available')
    occupied = sum(1 for status in spot_status.values() if status == 'occupied')
    
    print(f"\n📈 Summary:")
    print(f"Available spots: {available}")
    print(f"Occupied spots: {occupied}")
    print(f"Total spots: {len(spot_status)}")
    
    return spot_status

if __name__ == "__main__":
    try:
        spot_status = detect_cars_demo()
        print("\n✅ Demo completed successfully!")
        print("Run 'python app.py' to start the web interface")
    except Exception as e:
        print(f"❌ Error: {e}")
        print("Make sure you have installed the requirements: pip install -r requirements.txt")

