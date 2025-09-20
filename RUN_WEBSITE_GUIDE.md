# 🚀 Complete Guide: Run Website & View User Data

## **Step 1: Start the Website**

### **Option A: Quick Start (Recommended)**
```bash
# In your terminal/command prompt
cd C:\Users\Admin\Desktop\parking
python app.py
```

### **Option B: With Database Setup**
```bash
# First setup database (optional)
python setup_database.py

# Then start the website
python app.py
```

**✅ You should see:**
```
✅ YOLO model loaded successfully
INFO:__main__:Database initialized successfully
INFO:database:Created table: users
INFO:database:Created table: parking_lots
INFO:database:Created table: parking_spots
INFO:database:Created table: reservations
INFO:database:Created table: detection_history
INFO:database:Created table: user_messages
INFO:database:Created table: contact_submissions
INFO:__main__:Advanced database system initialized successfully
* Running on http://127.0.0.1:5000
* Running on http://0.0.0.0:5000
```

---

## **Step 2: Access the Website**

### **🌐 Open in Browser:**
- **Main Website**: http://localhost:5000
- **Demo Page**: http://localhost:5000/demo
- **Features Page**: http://localhost:5000/features
- **Contact Page**: http://localhost:5000/contact
- **Admin Dashboard**: http://localhost:5000/admin
- **Messages Viewer**: http://localhost:5000/messages

---

## **Step 3: Generate User Data**

### **3.1: Use the Demo Page**
1. **Go to**: http://localhost:5000/demo
2. **Upload an image** with cars
3. **Click "Detect Cars"** - this will save detection data
4. **Use Voice Assistant** - ask questions like:
   - "How many spots are available?"
   - "What are the parking prices?"
   - "Show me available spots"

### **3.2: Submit Contact Form**
1. **Go to**: http://localhost:5000/contact
2. **Fill out the form**:
   - Name: John Doe
   - Email: john@example.com
   - Subject: Parking Inquiry
   - Message: I need help with parking
3. **Click "Send Message"**

### **3.3: Use Cost Calculator**
1. **On Demo page**, scroll to "Cost Calculator"
2. **Enter duration** (e.g., 3 hours)
3. **Click "Calculate"** - this saves calculation data

---

## **Step 4: View Stored User Data**

### **Method 1: Web Interface (Easiest)**

#### **4.1: Messages Page**
- **URL**: http://localhost:5000/messages
- **Shows**: All user messages, voice queries, AI responses
- **Features**: Real-time statistics, auto-refresh

#### **4.2: Admin Dashboard**
- **URL**: http://localhost:5000/admin
- **Shows**: Complete analytics, message history, contact submissions
- **Features**: Data export, detailed statistics

### **Method 2: API Endpoints**

#### **4.3: Get All Messages**
```bash
curl http://localhost:5000/api/messages/demo
```

#### **4.4: Get Contact Submissions**
```bash
curl http://localhost:5000/api/contact-submissions
```

#### **4.5: Get Analytics**
```bash
curl http://localhost:5000/api/analytics
```

### **Method 3: Command Line Tool**

#### **4.6: Interactive Message Viewer**
```bash
python view_messages.py
```

**Choose options:**
- 1: View user messages
- 2: View contact form submissions
- 3: View both
- 4: Exit

### **Method 4: Direct Database Access**

#### **4.7: SQLite Database**
```bash
# Open database
sqlite3 parking.db

# View all messages
SELECT * FROM user_messages ORDER BY created_at DESC;

# View contact submissions
SELECT * FROM contact_submissions ORDER BY created_at DESC;

# View detection history
SELECT * FROM detection_history ORDER BY processed_at DESC;

# Exit
.quit
```

---

## **Step 5: What Data Gets Stored**

### **📊 User Messages Table**
- **user_id**: Who sent the message
- **message_type**: voice_query, general, etc.
- **message_content**: What the user said
- **response_content**: AI response
- **created_at**: When it was sent

### **📧 Contact Submissions Table**
- **name**: User's name
- **email**: User's email
- **subject**: Message subject
- **message**: Contact message
- **status**: pending/responded
- **created_at**: Submission time

### **🤖 Detection History Table**
- **lot_id**: Parking lot ID
- **image_path**: Path to processed image
- **detections_count**: Number of cars detected
- **processed_at**: Detection time

### **👥 Users Table**
- **username**: User login name
- **email**: User email
- **password_hash**: Encrypted password
- **created_at**: Account creation time

---

## **Step 6: Real-Time Monitoring**

### **6.1: Watch Terminal Logs**
Your terminal will show real-time activity:
```
INFO:__main__:Saved message from user demo_user: How many spots are available?...
INFO:__main__:Contact form submitted by John Doe (john@example.com)
INFO:werkzeug:127.0.0.1 - - [21/Sep/2025 01:24:53] "POST /api/voice-query HTTP/1.1" 200 -
```

### **6.2: Auto-Refresh Web Pages**
- **Messages page** refreshes every 30 seconds
- **Admin dashboard** shows live statistics
- **Real-time counters** update automatically

---

## **Step 7: Test Complete Workflow**

### **7.1: Complete User Journey**
1. **Visit**: http://localhost:5000
2. **Go to Demo**: http://localhost:5000/demo
3. **Upload image** with cars
4. **Detect cars** - see AI detection
5. **Ask voice question** - "How many spots available?"
6. **Use cost calculator** - calculate parking costs
7. **Submit contact form** - send a message
8. **View data**: http://localhost:5000/messages

### **7.2: Verify Data Storage**
1. **Check messages page** - should show your interactions
2. **Check admin dashboard** - should show statistics
3. **Check terminal logs** - should show save confirmations

---

## **Step 8: Troubleshooting**

### **Common Issues:**

#### **8.1: Website Won't Start**
```bash
# Check if port 5000 is in use
netstat -an | findstr :5000

# Try different port
python app.py --port 5001
```

#### **8.2: Database Errors**
```bash
# Recreate database
rm parking.db
python app.py
```

#### **8.3: No Data Showing**
- **Check**: Are you actually using the demo features?
- **Verify**: Look at terminal logs for save confirmations
- **Refresh**: Messages page auto-refreshes every 30 seconds

#### **8.4: Permission Errors**
```bash
# Run as administrator (Windows)
# Or check file permissions
```

---

## **Step 9: Advanced Features**

### **9.1: Export Data**
- **Admin dashboard** has export button
- **Downloads JSON** with all data
- **Includes statistics** and analytics

### **9.2: Database Backup**
```bash
# Backup SQLite database
copy parking.db parking_backup.db

# Or use SQLite backup
sqlite3 parking.db ".backup parking_backup.db"
```

### **9.3: Multiple Users**
- **Register users**: Use `/api/auth/register`
- **Login users**: Use `/api/auth/login`
- **Track individual users**: Each user gets unique ID

---

## **🎉 Success Checklist**

- ✅ **Website running** on http://localhost:5000
- ✅ **Database initialized** with all tables
- ✅ **Demo page working** - can upload images
- ✅ **AI detection working** - detects cars in images
- ✅ **Voice assistant working** - responds to questions
- ✅ **Data being saved** - check terminal logs
- ✅ **Messages page showing data** - http://localhost:5000/messages
- ✅ **Admin dashboard working** - http://localhost:5000/admin

---

## **📱 Quick Access URLs**

| Feature | URL | Description |
|---------|-----|-------------|
| **Home** | http://localhost:5000 | Main website |
| **Demo** | http://localhost:5000/demo | AI detection demo |
| **Messages** | http://localhost:5000/messages | View user data |
| **Admin** | http://localhost:5000/admin | Admin dashboard |
| **Features** | http://localhost:5000/features | Feature overview |
| **Contact** | http://localhost:5000/contact | Contact form |

---

**🚗 Your AI Parking Spot Detector is now fully operational with complete user data tracking! ✨**
