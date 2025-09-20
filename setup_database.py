#!/usr/bin/env python3
"""
Database setup script for AI Parking Spot Detector
Allows easy switching between different database types
"""

import json
import os
import sys
from database import DatabaseManager, DatabaseInitializer, get_database_config

def load_config(config_name: str = None):
    """Load database configuration"""
    if config_name and os.path.exists('database_config.json'):
        with open('database_config.json', 'r') as f:
            configs = json.load(f)
            if config_name in configs:
                return configs[config_name]
    
    # Fallback to environment variables
    return get_database_config()

def test_connection(config):
    """Test database connection"""
    print(f"🔌 Testing connection to {config['type']} database...")
    
    try:
        db = DatabaseManager(**config)
        with db.get_cursor() as cursor:
            if config['type'] == 'sqlite':
                cursor.execute("SELECT 1")
            elif config['type'] == 'mysql':
                cursor.execute("SELECT 1")
            elif config['type'] == 'postgresql':
                cursor.execute("SELECT 1")
        
        print("✅ Database connection successful!")
        return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

def setup_database(config):
    """Setup database with tables"""
    print(f"🗄️  Setting up {config['type']} database...")
    
    try:
        db = DatabaseManager(**config)
        initializer = DatabaseInitializer(db)
        initializer.create_tables()
        print("✅ Database setup completed successfully!")
        return True
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        return False

def show_available_configs():
    """Show available database configurations"""
    if os.path.exists('database_config.json'):
        with open('database_config.json', 'r') as f:
            configs = json.load(f)
        
        print("📋 Available database configurations:")
        print("=" * 50)
        for name, config in configs.items():
            print(f"🔹 {name}: {config['description']}")
            print(f"   Type: {config['type']}")
            if 'host' in config:
                print(f"   Host: {config['host']}:{config['port']}")
            print()
    else:
        print("📋 Using environment variables for database configuration")

def create_env_file(config):
    """Create .env file with database configuration"""
    env_content = f"""# Database Configuration
DB_TYPE={config['type']}
DB_HOST={config.get('host', 'localhost')}
DB_PORT={config.get('port', '3306')}
DB_USER={config.get('user', 'root')}
DB_PASSWORD={config.get('password', '')}
DB_NAME={config.get('database', 'parking_db')}

# Other Configuration
SECRET_KEY=your-secret-key-here
GEMINI_API_KEY=your_gemini_api_key_here
"""
    
    with open('.env', 'w') as f:
        f.write(env_content)
    
    print("📝 Created .env file with database configuration")

def main():
    """Main setup function"""
    print("🚗 AI Parking Spot Detector - Database Setup")
    print("=" * 50)
    
    # Show available configurations
    show_available_configs()
    
    # Get configuration choice
    print("Choose database configuration:")
    print("1. SQLite (local, default)")
    print("2. MySQL (server)")
    print("3. PostgreSQL (server)")
    print("4. Custom configuration")
    print("5. Use existing .env file")
    
    choice = input("\nEnter your choice (1-5): ").strip()
    
    config = None
    
    if choice == '1':
        config = load_config('sqlite')
    elif choice == '2':
        config = load_config('mysql')
    elif choice == '3':
        config = load_config('postgresql')
    elif choice == '4':
        print("\nEnter custom database configuration:")
        config = {
            'type': input("Database type (sqlite/mysql/postgresql): ").strip(),
            'host': input("Host (default: localhost): ").strip() or 'localhost',
            'port': int(input("Port (default: 3306): ").strip() or '3306'),
            'user': input("Username: ").strip(),
            'password': input("Password: ").strip(),
            'database': input("Database name: ").strip()
        }
    elif choice == '5':
        config = get_database_config()
    else:
        print("❌ Invalid choice")
        return
    
    print(f"\n📊 Selected configuration: {config['type']}")
    
    # Test connection
    if not test_connection(config):
        print("\n❌ Cannot proceed with database setup due to connection failure")
        return
    
    # Setup database
    if setup_database(config):
        # Create .env file
        create_env_file(config)
        print("\n🎉 Database setup completed successfully!")
        print("\nNext steps:")
        print("1. Update the .env file with your actual credentials")
        print("2. Run: python app.py")
        print("3. Visit: http://localhost:5000")
    else:
        print("\n❌ Database setup failed")

if __name__ == "__main__":
    main()
