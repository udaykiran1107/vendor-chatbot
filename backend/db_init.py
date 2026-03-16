"""
Database Initialization - Creates all required tables with proper schema
"""

import sqlite3
import os

DB_PATH = 'bookings.db'

def init_db(db_path=DB_PATH):
    """Initialize database with complete schema"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    print("\n" + "="*70)
    print("🗄️  INITIALIZING DATABASE...")
    print("="*70)
    
    # ============================================================
    # VENDORS TABLE - Store vendor information
    # ============================================================
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS vendors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            vendor_id TEXT UNIQUE NOT NULL,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            is_verified INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ vendors table created")
    
    # ============================================================
    # BOOKINGS TABLE - Store orders
    # ============================================================
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT UNIQUE NOT NULL,
            vendor_id TEXT NOT NULL,
            order_summary TEXT,
            subtotal REAL DEFAULT 0,
            gst REAL DEFAULT 0,
            shipping REAL DEFAULT 0,
            total_amount REAL DEFAULT 0,
            status TEXT DEFAULT 'PENDING',
            stripe_session_id TEXT,
            payment_status TEXT DEFAULT 'PENDING',
            delivery_status TEXT DEFAULT 'ORDER_PLACED',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(vendor_id) REFERENCES vendors(vendor_id) ON DELETE CASCADE
        )
    ''')
    print("✅ bookings table created")
    
    # ============================================================
    # ORDER_ITEMS TABLE - Store individual items in each order
    # ============================================================
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL,
            product_name TEXT NOT NULL,
            product_key TEXT NOT NULL,
            qty INTEGER DEFAULT 1,
            unit TEXT DEFAULT 'crate',
            unit_price REAL DEFAULT 0,
            item_total REAL DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES bookings(order_id) ON DELETE CASCADE
        )
    ''')
    print("✅ order_items table created")
    
    # ============================================================
    # ADDRESSES TABLE - Store delivery addresses
    # ============================================================
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS addresses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id TEXT NOT NULL UNIQUE,
            vendor_id TEXT NOT NULL,
            address_line1 TEXT NOT NULL,
            address_line2 TEXT,
            city TEXT NOT NULL,
            state TEXT NOT NULL,
            pincode TEXT NOT NULL,
            country TEXT DEFAULT 'India',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(order_id) REFERENCES bookings(order_id) ON DELETE CASCADE,
            FOREIGN KEY(vendor_id) REFERENCES vendors(vendor_id) ON DELETE CASCADE
        )
    ''')
    print("✅ addresses table created")
    
    # ============================================================
    # OTP_CODES TABLE - Store OTP for registration
    # ============================================================
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS otp_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            otp_code TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP,
            is_used INTEGER DEFAULT 0
        )
    ''')
    print("✅ otp_codes table created")
    
    # ============================================================
    # VERIFICATION_ATTEMPTS TABLE - Track registration attempts
    # ============================================================
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS verification_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL,
            attempt_count INTEGER DEFAULT 0,
            last_attempt TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    print("✅ verification_attempts table created")
    
    conn.commit()
    conn.close()
    
    print("="*70)
    print("✅ DATABASE INITIALIZED SUCCESSFULLY!")
    print("="*70 + "\n")

if __name__ == '__main__':
    init_db()