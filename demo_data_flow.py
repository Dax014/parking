#!/usr/bin/env python3
"""
Demonstration script showing how user data flows through the system
"""

import requests
import json
import time

def test_website_data_flow():
    """Demonstrate complete data flow through the website"""
    
    base_url = "http://localhost:5000"
    
    print("🚗 AI Parking Spot Detector - Data Flow Demonstration")
    print("=" * 60)
    
    # Step 1: Check if website is running
    print("\n1️⃣ Checking if website is running...")
    try:
        response = requests.get(f"{base_url}/api/health")
        if response.status_code == 200:
            health_data = response.json()
            print(f"✅ Website is running!")
            print(f"   Status: {health_data['status']}")
            print(f"   YOLO Available: {health_data['yolo_available']}")
            print(f"   Gemini Available: {health_data['gemini_available']}")
        else:
            print("❌ Website is not responding")
            return
    except Exception as e:
        print(f"❌ Cannot connect to website: {e}")
        print("   Make sure to run: python app.py")
        return
    
    # Step 2: Send a voice query
    print("\n2️⃣ Sending voice query...")
    try:
        voice_data = {
            "query": "How many parking spots are available?",
            "user_id": "demo_user"
        }
        response = requests.post(f"{base_url}/api/voice-query", json=voice_data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Voice query processed!")
            print(f"   User: {voice_data['user_id']}")
            print(f"   Query: {voice_data['query']}")
            print(f"   Response: {result['response']}")
        else:
            print(f"❌ Voice query failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Voice query error: {e}")
    
    # Step 3: Submit contact form
    print("\n3️⃣ Submitting contact form...")
    try:
        contact_data = {
            "name": "Demo User",
            "email": "demo@example.com",
            "subject": "Parking Inquiry",
            "message": "I would like to know more about your parking system."
        }
        response = requests.post(f"{base_url}/api/contact", json=contact_data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Contact form submitted!")
            print(f"   Name: {contact_data['name']}")
            print(f"   Email: {contact_data['email']}")
            print(f"   Subject: {contact_data['subject']}")
            print(f"   Submission ID: {result['submission_id']}")
        else:
            print(f"❌ Contact form failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Contact form error: {e}")
    
    # Step 4: Save a general message
    print("\n4️⃣ Saving general message...")
    try:
        message_data = {
            "user_id": "demo_user",
            "message_type": "general",
            "message_content": "This is a test message to verify data storage"
        }
        response = requests.post(f"{base_url}/api/messages", json=message_data)
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Message saved!")
            print(f"   User: {message_data['user_id']}")
            print(f"   Type: {message_data['message_type']}")
            print(f"   Content: {message_data['message_content']}")
            print(f"   Message ID: {result['message_id']}")
        else:
            print(f"❌ Message save failed: {response.status_code}")
    except Exception as e:
        print(f"❌ Message save error: {e}")
    
    # Step 5: View stored messages
    print("\n5️⃣ Retrieving stored messages...")
    try:
        response = requests.get(f"{base_url}/api/messages/demo")
        if response.status_code == 200:
            messages = response.json()
            print(f"✅ Retrieved {len(messages)} messages!")
            
            for i, msg in enumerate(messages[:3], 1):  # Show first 3 messages
                print(f"\n   Message {i}:")
                print(f"   ├─ ID: {msg['id']}")
                print(f"   ├─ User: {msg['user_id']}")
                print(f"   ├─ Type: {msg['message_type']}")
                print(f"   ├─ Content: {msg['message_content'][:50]}...")
                print(f"   ├─ Response: {msg['response_content'][:50] if msg['response_content'] else 'None'}...")
                print(f"   └─ Time: {msg['created_at']}")
        else:
            print(f"❌ Failed to retrieve messages: {response.status_code}")
    except Exception as e:
        print(f"❌ Message retrieval error: {e}")
    
    # Step 6: Show website URLs
    print("\n6️⃣ Website Access URLs:")
    print("   🌐 Main Website: http://localhost:5000")
    print("   🎮 Demo Page: http://localhost:5000/demo")
    print("   💬 Messages: http://localhost:5000/messages")
    print("   ⚙️  Admin: http://localhost:5000/admin")
    print("   📞 Contact: http://localhost:5000/contact")
    print("   ✨ Features: http://localhost:5000/features")
    
    # Step 7: Show data storage summary
    print("\n7️⃣ Data Storage Summary:")
    print("   📊 All user interactions are automatically saved")
    print("   💾 Data stored in SQLite database (parking.db)")
    print("   🔄 Real-time updates on web pages")
    print("   📈 Analytics available in admin dashboard")
    print("   📤 Data can be exported as JSON")
    
    print("\n🎉 Demonstration completed!")
    print("   Visit the URLs above to see the data in action!")

if __name__ == "__main__":
    test_website_data_flow()
