# 🗄️ Database Setup Guide - AI Parking Spot Detector

This guide shows you how to set up different database configurations for your AI Parking Spot Detector.

## 📋 Supported Databases

### 1. **SQLite (Local) - Default**
- ✅ **No setup required**
- ✅ **Perfect for development and demos**
- ✅ **Single file database**
- ❌ **Not suitable for production with multiple users**

### 2. **MySQL (Server)**
- ✅ **Production ready**
- ✅ **High performance**
- ✅ **Supports multiple concurrent users**
- ✅ **Cloud hosting available (AWS RDS, Google Cloud SQL)**

### 3. **PostgreSQL (Server)**
- ✅ **Production ready**
- ✅ **Advanced features**
- ✅ **Excellent for complex queries**
- ✅ **Cloud hosting available**

## 🚀 Quick Setup

### Option 1: Automated Setup (Recommended)

```bash
# Run the database setup script
python setup_database.py
```

This will guide you through:
1. Choosing database type
2. Testing connection
3. Creating tables
4. Generating configuration files

### Option 2: Manual Setup

#### For SQLite (Default):
```bash
# No additional setup needed
python app.py
```

#### For MySQL:
```bash
# Install MySQL driver
pip install pymysql

# Set environment variables
export DB_TYPE=mysql
export DB_HOST=localhost
export DB_PORT=3306
export DB_USER=root
export DB_PASSWORD=your_password
export DB_NAME=parking_db

# Run the app
python app.py
```

#### For PostgreSQL:
```bash
# Install PostgreSQL driver
pip install psycopg2-binary

# Set environment variables
export DB_TYPE=postgresql
export DB_HOST=localhost
export DB_PORT=5432
export DB_USER=postgres
export DB_PASSWORD=your_password
export DB_NAME=parking_db

# Run the app
python app.py
```

## 🔧 Configuration Files

### Environment Variables (.env)
```env
# Database Configuration
DB_TYPE=mysql
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=your_password
DB_NAME=parking_db

# Other Configuration
SECRET_KEY=your-secret-key-here
GEMINI_API_KEY=your_gemini_api_key_here
```

### Database Config (database_config.json)
```json
{
  "mysql": {
    "type": "mysql",
    "host": "localhost",
    "port": 3306,
    "user": "root",
    "password": "your_password",
    "database": "parking_db"
  }
}
```

## 🌐 Cloud Database Setup

### AWS RDS (MySQL)
1. **Create RDS instance** in AWS Console
2. **Configure security groups** to allow your IP
3. **Get connection details** (endpoint, port, credentials)
4. **Update configuration**:

```env
DB_TYPE=mysql
DB_HOST=your-rds-endpoint.region.rds.amazonaws.com
DB_PORT=3306
DB_USER=admin
DB_PASSWORD=your_rds_password
DB_NAME=parking_db
```

### Google Cloud SQL (PostgreSQL)
1. **Create Cloud SQL instance** in Google Cloud Console
2. **Configure authorized networks**
3. **Get connection details**
4. **Update configuration**:

```env
DB_TYPE=postgresql
DB_HOST=your-instance-ip
DB_PORT=5432
DB_USER=postgres
DB_PASSWORD=your_password
DB_NAME=parking_db
```

### DigitalOcean Managed Database
1. **Create managed database** in DigitalOcean
2. **Configure trusted sources**
3. **Get connection string**
4. **Update configuration**

## 📊 Database Schema

The system creates these tables automatically:

### Core Tables
- **users** - User accounts and authentication
- **parking_lots** - Parking lot information
- **parking_spots** - Individual parking spot data
- **reservations** - Spot reservations and bookings

### Analytics Tables
- **detection_history** - AI detection logs
- **user_messages** - User interactions and voice queries
- **contact_submissions** - Contact form data

## 🔍 Testing Database Connection

### Test SQLite:
```bash
python -c "from database import DatabaseManager; db = DatabaseManager(type='sqlite'); print('✅ SQLite connection successful')"
```

### Test MySQL:
```bash
python -c "from database import DatabaseManager; db = DatabaseManager(type='mysql', host='localhost', user='root', password='password', database='parking_db'); print('✅ MySQL connection successful')"
```

### Test PostgreSQL:
```bash
python -c "from database import DatabaseManager; db = DatabaseManager(type='postgresql', host='localhost', user='postgres', password='password', database='parking_db'); print('✅ PostgreSQL connection successful')"
```

## 🛠️ Troubleshooting

### Common Issues:

#### 1. **Connection Refused**
```
❌ Error: (2003, "Can't connect to MySQL server")
```
**Solution**: Check if MySQL/PostgreSQL is running and accessible

#### 2. **Authentication Failed**
```
❌ Error: (1045, "Access denied for user 'root'@'localhost'")
```
**Solution**: Verify username and password

#### 3. **Database Not Found**
```
❌ Error: (1049, "Unknown database 'parking_db'")
```
**Solution**: Create the database first:
```sql
CREATE DATABASE parking_db;
```

#### 4. **Driver Not Found**
```
❌ Error: No module named 'pymysql'
```
**Solution**: Install the required driver:
```bash
pip install pymysql  # For MySQL
pip install psycopg2-binary  # For PostgreSQL
```

## 📈 Performance Optimization

### For MySQL:
```sql
-- Add indexes for better performance
CREATE INDEX idx_user_messages_created_at ON user_messages(created_at);
CREATE INDEX idx_reservations_user_id ON reservations(user_id);
CREATE INDEX idx_parking_spots_lot_id ON parking_spots(lot_id);
```

### For PostgreSQL:
```sql
-- Add indexes for better performance
CREATE INDEX idx_user_messages_created_at ON user_messages(created_at);
CREATE INDEX idx_reservations_user_id ON reservations(user_id);
CREATE INDEX idx_parking_spots_lot_id ON parking_spots(lot_id);
```

## 🔒 Security Best Practices

### 1. **Use Environment Variables**
Never hardcode database credentials in your code.

### 2. **Restrict Database Access**
- Use specific user accounts with minimal privileges
- Restrict access by IP address
- Use SSL connections for remote databases

### 3. **Regular Backups**
```bash
# MySQL backup
mysqldump -u root -p parking_db > backup.sql

# PostgreSQL backup
pg_dump -U postgres parking_db > backup.sql
```

### 4. **Monitor Performance**
- Use database monitoring tools
- Set up alerts for connection issues
- Monitor query performance

## 🚀 Production Deployment

### 1. **Use Connection Pooling**
For high-traffic applications, consider using connection pooling.

### 2. **Database Migrations**
Use migration tools to manage schema changes.

### 3. **Monitoring**
Set up monitoring for:
- Connection count
- Query performance
- Error rates
- Disk usage

## 📞 Support

If you encounter issues:

1. **Check the logs**: Look for error messages in the console
2. **Test connection**: Use the test commands above
3. **Verify configuration**: Ensure all environment variables are correct
4. **Check network**: Ensure database server is accessible

## 🎉 Success!

Once your database is set up, you'll have:

- ✅ **Persistent data storage**
- ✅ **User management system**
- ✅ **Message tracking**
- ✅ **Analytics and reporting**
- ✅ **Scalable architecture**

**Your AI Parking Spot Detector is now ready for production! 🚗✨**
