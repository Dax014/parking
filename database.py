#!/usr/bin/env python3
"""
Database connection and management module for AI Parking Spot Detector
Supports SQLite (local) and MySQL/PostgreSQL (server) databases
"""

import sqlite3
import os
import logging
from typing import Optional, Dict, Any, List
from contextlib import contextmanager
import json

# Try to import server database drivers
try:
    import pymysql
    MYSQL_AVAILABLE = True
except ImportError:
    MYSQL_AVAILABLE = False

try:
    import psycopg2
    POSTGRESQL_AVAILABLE = True
except ImportError:
    POSTGRESQL_AVAILABLE = False

logger = logging.getLogger(__name__)

class DatabaseManager:
    """Database manager supporting multiple database types"""
    
    def __init__(self, db_type: str = 'sqlite', **kwargs):
        self.db_type = db_type.lower()
        self.config = kwargs
        self.connection = None
        
    def get_connection(self):
        """Get database connection based on type"""
        if self.db_type == 'sqlite':
            return self._get_sqlite_connection()
        elif self.db_type == 'mysql':
            return self._get_mysql_connection()
        elif self.db_type == 'postgresql':
            return self._get_postgresql_connection()
        else:
            raise ValueError(f"Unsupported database type: {self.db_type}")
    
    def _get_sqlite_connection(self):
        """Get SQLite connection"""
        db_path = self.config.get('database', 'parking.db')
        return sqlite3.connect(db_path)
    
    def _get_mysql_connection(self):
        """Get MySQL connection"""
        if not MYSQL_AVAILABLE:
            raise ImportError("pymysql not installed. Run: pip install pymysql")
        
        return pymysql.connect(
            host=self.config.get('host', 'localhost'),
            port=self.config.get('port', 3306),
            user=self.config.get('user', 'root'),
            password=self.config.get('password', ''),
            database=self.config.get('database', 'parking_db'),
            charset='utf8mb4'
        )
    
    def _get_postgresql_connection(self):
        """Get PostgreSQL connection"""
        if not POSTGRESQL_AVAILABLE:
            raise ImportError("psycopg2 not installed. Run: pip install psycopg2-binary")
        
        return psycopg2.connect(
            host=self.config.get('host', 'localhost'),
            port=self.config.get('port', 5432),
            user=self.config.get('user', 'postgres'),
            password=self.config.get('password', ''),
            database=self.config.get('database', 'parking_db')
        )
    
    @contextmanager
    def get_cursor(self):
        """Context manager for database cursor"""
        conn = None
        cursor = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            yield cursor
            conn.commit()
        except Exception as e:
            if conn:
                conn.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()
    
    def execute_query(self, query: str, params: tuple = None) -> List[Dict]:
        """Execute a SELECT query and return results"""
        with self.get_cursor() as cursor:
            cursor.execute(query, params or ())
            
            if self.db_type == 'sqlite':
                columns = [description[0] for description in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
            else:
                # For MySQL/PostgreSQL, convert to dict
                columns = [desc[0] for desc in cursor.description] if cursor.description else []
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
    
    def execute_update(self, query: str, params: tuple = None) -> int:
        """Execute an INSERT/UPDATE/DELETE query and return affected rows"""
        with self.get_cursor() as cursor:
            cursor.execute(query, params or ())
            return cursor.rowcount

class DatabaseInitializer:
    """Initialize database tables and schema"""
    
    def __init__(self, db_manager: DatabaseManager):
        self.db = db_manager
    
    def create_tables(self):
        """Create all required tables"""
        tables = self._get_table_definitions()
        
        for table_name, table_sql in tables.items():
            try:
                self.db.execute_update(table_sql)
                logger.info(f"Created table: {table_name}")
            except Exception as e:
                logger.error(f"Error creating table {table_name}: {e}")
                raise
    
    def _get_table_definitions(self):
        """Get table definitions based on database type"""
        if self.db.db_type == 'sqlite':
            return self._get_sqlite_tables()
        elif self.db.db_type == 'mysql':
            return self._get_mysql_tables()
        elif self.db.db_type == 'postgresql':
            return self._get_postgresql_tables()
        else:
            raise ValueError(f"Unsupported database type: {self.db.db_type}")
    
    def _get_sqlite_tables(self):
        """SQLite table definitions"""
        return {
            'users': '''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
            ''',
            'parking_lots': '''
                CREATE TABLE IF NOT EXISTS parking_lots (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    location TEXT NOT NULL,
                    total_spots INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1
                )
            ''',
            'parking_spots': '''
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
            ''',
            'reservations': '''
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
            ''',
            'detection_history': '''
                CREATE TABLE IF NOT EXISTS detection_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lot_id INTEGER,
                    image_path TEXT,
                    detections_count INTEGER,
                    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (lot_id) REFERENCES parking_lots (id)
                )
            ''',
            'user_messages': '''
                CREATE TABLE IF NOT EXISTS user_messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    message_type TEXT NOT NULL,
                    message_content TEXT NOT NULL,
                    response_content TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''',
            'contact_submissions': '''
                CREATE TABLE IF NOT EXISTS contact_submissions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    subject TEXT,
                    message TEXT NOT NULL,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''
        }
    
    def _get_mysql_tables(self):
        """MySQL table definitions"""
        return {
            'users': '''
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT TRUE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''',
            'parking_lots': '''
                CREATE TABLE IF NOT EXISTS parking_lots (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    location VARCHAR(255) NOT NULL,
                    total_spots INT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT TRUE
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''',
            'parking_spots': '''
                CREATE TABLE IF NOT EXISTS parking_spots (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    lot_id INT,
                    spot_id VARCHAR(10) NOT NULL,
                    x1 INT,
                    y1 INT,
                    x2 INT,
                    y2 INT,
                    price_per_hour DECIMAL(5,2) DEFAULT 2.50,
                    status VARCHAR(20) DEFAULT 'available',
                    FOREIGN KEY (lot_id) REFERENCES parking_lots (id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''',
            'reservations': '''
                CREATE TABLE IF NOT EXISTS reservations (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    spot_id INT,
                    reserved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    status VARCHAR(20) DEFAULT 'active',
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    FOREIGN KEY (spot_id) REFERENCES parking_spots (id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''',
            'detection_history': '''
                CREATE TABLE IF NOT EXISTS detection_history (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    lot_id INT,
                    image_path VARCHAR(500),
                    detections_count INT,
                    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (lot_id) REFERENCES parking_lots (id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''',
            'user_messages': '''
                CREATE TABLE IF NOT EXISTS user_messages (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    user_id INT,
                    message_type VARCHAR(50) NOT NULL,
                    message_content TEXT NOT NULL,
                    response_content TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            ''',
            'contact_submissions': '''
                CREATE TABLE IF NOT EXISTS contact_submissions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) NOT NULL,
                    subject VARCHAR(200),
                    message TEXT NOT NULL,
                    status VARCHAR(20) DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
            '''
        }
    
    def _get_postgresql_tables(self):
        """PostgreSQL table definitions"""
        return {
            'users': '''
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    username VARCHAR(50) UNIQUE NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    password_hash VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT TRUE
                )
            ''',
            'parking_lots': '''
                CREATE TABLE IF NOT EXISTS parking_lots (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    location VARCHAR(255) NOT NULL,
                    total_spots INTEGER NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT TRUE
                )
            ''',
            'parking_spots': '''
                CREATE TABLE IF NOT EXISTS parking_spots (
                    id SERIAL PRIMARY KEY,
                    lot_id INTEGER,
                    spot_id VARCHAR(10) NOT NULL,
                    x1 INTEGER,
                    y1 INTEGER,
                    x2 INTEGER,
                    y2 INTEGER,
                    price_per_hour DECIMAL(5,2) DEFAULT 2.50,
                    status VARCHAR(20) DEFAULT 'available',
                    FOREIGN KEY (lot_id) REFERENCES parking_lots (id)
                )
            ''',
            'reservations': '''
                CREATE TABLE IF NOT EXISTS reservations (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER,
                    spot_id INTEGER,
                    reserved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    expires_at TIMESTAMP,
                    status VARCHAR(20) DEFAULT 'active',
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    FOREIGN KEY (spot_id) REFERENCES parking_spots (id)
                )
            ''',
            'detection_history': '''
                CREATE TABLE IF NOT EXISTS detection_history (
                    id SERIAL PRIMARY KEY,
                    lot_id INTEGER,
                    image_path VARCHAR(500),
                    detections_count INTEGER,
                    processed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (lot_id) REFERENCES parking_lots (id)
                )
            ''',
            'user_messages': '''
                CREATE TABLE IF NOT EXISTS user_messages (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER,
                    message_type VARCHAR(50) NOT NULL,
                    message_content TEXT NOT NULL,
                    response_content TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''',
            'contact_submissions': '''
                CREATE TABLE IF NOT EXISTS contact_submissions (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) NOT NULL,
                    subject VARCHAR(200),
                    message TEXT NOT NULL,
                    status VARCHAR(20) DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''
        }

def get_database_config():
    """Get database configuration from environment variables"""
    return {
        'type': os.getenv('DB_TYPE', 'sqlite'),
        'host': os.getenv('DB_HOST', 'localhost'),
        'port': int(os.getenv('DB_PORT', '3306')),
        'user': os.getenv('DB_USER', 'root'),
        'password': os.getenv('DB_PASSWORD', ''),
        'database': os.getenv('DB_NAME', 'parking_db')
    }

def initialize_database():
    """Initialize database with tables"""
    config = get_database_config()
    db_manager = DatabaseManager(**config)
    initializer = DatabaseInitializer(db_manager)
    
    try:
        initializer.create_tables()
        logger.info("Database initialized successfully")
        return db_manager
    except Exception as e:
        logger.error(f"Database initialization failed: {e}")
        raise

# Example usage
if __name__ == "__main__":
    # Test database connection
    config = get_database_config()
    print(f"Database configuration: {config}")
    
    try:
        db = DatabaseManager(**config)
        initializer = DatabaseInitializer(db)
        initializer.create_tables()
        print("✅ Database initialized successfully!")
    except Exception as e:
        print(f"❌ Database initialization failed: {e}")
