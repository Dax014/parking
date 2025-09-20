#!/usr/bin/env python3
"""
Simple command-line tool to view user messages from the database
"""

import sqlite3
import json
from datetime import datetime

def view_messages():
    """View all user messages from the database"""
    try:
        # Connect to database
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        # Get all messages
        cursor.execute('''
            SELECT id, user_id, message_type, message_content, response_content, created_at
            FROM user_messages 
            ORDER BY created_at DESC
        ''')
        
        messages = cursor.fetchall()
        conn.close()
        
        if not messages:
            print("📭 No messages found in the database.")
            return
        
        print(f"📬 Found {len(messages)} messages:\n")
        print("=" * 80)
        
        for msg in messages:
            msg_id, user_id, msg_type, content, response, created_at = msg
            
            print(f"🆔 Message ID: {msg_id}")
            print(f"👤 User: {user_id or 'Anonymous'}")
            print(f"🏷️  Type: {msg_type}")
            print(f"📅 Time: {created_at}")
            print(f"💬 Message: {content}")
            
            if response:
                print(f"🤖 AI Response: {response}")
            
            print("-" * 80)
        
        # Show statistics
        print("\n📊 Statistics:")
        print(f"   Total Messages: {len(messages)}")
        
        # Count by type
        types = {}
        for msg in messages:
            msg_type = msg[2] or 'general'
            types[msg_type] = types.get(msg_type, 0) + 1
        
        for msg_type, count in types.items():
            print(f"   {msg_type.title()}: {count}")
        
        # Recent messages (last 24 hours)
        recent_count = 0
        now = datetime.now()
        for msg in messages:
            msg_time = datetime.strptime(msg[5], '%Y-%m-%d %H:%M:%S')
            if (now - msg_time).total_seconds() < 86400:  # 24 hours
                recent_count += 1
        
        print(f"   Recent (24h): {recent_count}")
        
    except Exception as e:
        print(f"❌ Error: {e}")

def view_contact_submissions():
    """View contact form submissions"""
    try:
        conn = sqlite3.connect('parking.db')
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, email, subject, message, status, created_at
            FROM contact_submissions 
            ORDER BY created_at DESC
        ''')
        
        submissions = cursor.fetchall()
        conn.close()
        
        if not submissions:
            print("📭 No contact form submissions found.")
            return
        
        print(f"📧 Found {len(submissions)} contact form submissions:\n")
        print("=" * 80)
        
        for sub in submissions:
            sub_id, name, email, subject, message, status, created_at = sub
            
            print(f"🆔 Submission ID: {sub_id}")
            print(f"👤 Name: {name}")
            print(f"📧 Email: {email}")
            print(f"📋 Subject: {subject or 'No subject'}")
            print(f"📅 Time: {created_at}")
            print(f"📝 Message: {message}")
            print(f"📊 Status: {status}")
            print("-" * 80)
        
    except Exception as e:
        print(f"❌ Error: {e}")

def main():
    """Main function"""
    print("🚗 AI Parking Spot Detector - Message Viewer")
    print("=" * 50)
    
    while True:
        print("\nChoose an option:")
        print("1. View user messages")
        print("2. View contact form submissions")
        print("3. View both")
        print("4. Exit")
        
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == '1':
            view_messages()
        elif choice == '2':
            view_contact_submissions()
        elif choice == '3':
            view_messages()
            print("\n" + "=" * 50)
            view_contact_submissions()
        elif choice == '4':
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice. Please enter 1-4.")

if __name__ == "__main__":
    main()
