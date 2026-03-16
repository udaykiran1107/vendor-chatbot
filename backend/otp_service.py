"""
OTP Service - Generate, store, and verify OTP codes
"""

import sqlite3
import random
from datetime import datetime, timedelta

DB_PATH = 'bookings.db'


def init_otp_table():
    """Initialize OTP table if not exists"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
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
    
    conn.commit()
    conn.close()
    print("✅ OTP table initialized")


def generate_otp():
    """Generate 6-digit OTP"""
    otp = str(random.randint(100000, 999999))
    print(f"🔐 Generated OTP: {otp}")
    return otp


def save_otp(email, otp_code, valid_minutes=10):
    """
    Save OTP to database
    
    Args:
        email: Email address
        otp_code: OTP code (6 digits)
        valid_minutes: How long OTP is valid (default 10 mins)
    
    Returns:
        True if saved, False otherwise
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Mark previous OTPs as used
        cursor.execute(
            'UPDATE otp_codes SET is_used = 1 WHERE email = ? AND is_used = 0',
            (email,)
        )
        
        # Calculate expiry time
        expires_at = datetime.now() + timedelta(minutes=valid_minutes)
        
        # Insert new OTP
        cursor.execute('''
            INSERT INTO otp_codes (email, otp_code, expires_at, is_used)
            VALUES (?, ?, ?, ?)
        ''', (email, str(otp_code).strip(), expires_at, 0))
        
        conn.commit()
        conn.close()
        
        print(f"✅ OTP saved for {email}: {otp_code}")
        print(f"   Expires at: {expires_at}")
        return True
    
    except Exception as e:
        print(f"❌ Error saving OTP: {e}")
        return False


def verify_otp(email, otp_code):
    """
    Verify OTP code
    
    Args:
        email: Email address
        otp_code: OTP code to verify
    
    Returns:
        True if valid, False otherwise
    """
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Clean and strip
        email = str(email).strip().lower()
        otp_code = str(otp_code).strip()
        
        print(f"🔍 Verifying OTP:")
        print(f"   Email: {email}")
        print(f"   OTP: {otp_code}")
        
        # Check if OTP exists and is valid
        cursor.execute('''
            SELECT * FROM otp_codes 
            WHERE email = ? AND otp_code = ? AND is_used = 0
            ORDER BY created_at DESC LIMIT 1
        ''', (email, otp_code))
        
        result = cursor.fetchone()
        conn.close()
        
        if not result:
            print(f"❌ No matching OTP found for {email}")
            return False
        
        # Check if expired
        otp_id, stored_email, stored_otp, created_at, expires_at, is_used = result
        
        expires_dt = datetime.fromisoformat(expires_at)
        now = datetime.now()
        
        print(f"   Stored OTP: {stored_otp}")
        print(f"   Created: {created_at}")
        print(f"   Expires: {expires_at}")
        print(f"   Now: {now}")
        
        if now > expires_dt:
            print(f"❌ OTP has expired!")
            return False
        
        if stored_otp != otp_code:
            print(f"❌ OTP mismatch!")
            return False
        
        # Mark as used
        mark_otp_as_used(email, otp_code)
        
        print(f"✅ OTP verified successfully!")
        return True
    
    except Exception as e:
        print(f"❌ Error verifying OTP: {e}")
        import traceback
        traceback.print_exc()
        return False


def mark_otp_as_used(email, otp_code):
    """Mark OTP as used"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE otp_codes SET is_used = 1 
            WHERE email = ? AND otp_code = ?
        ''', (email, otp_code))
        
        conn.commit()
        conn.close()
        
        print(f"✅ OTP marked as used")
        return True
    
    except Exception as e:
        print(f"❌ Error marking OTP as used: {e}")
        return False


def clear_otp(email):
    """Clear all OTPs for email"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            'UPDATE otp_codes SET is_used = 1 WHERE email = ?',
            (email,)
        )
        
        conn.commit()
        conn.close()
        
        print(f"✅ OTP cleared for {email}")
        return True
    
    except Exception as e:
        print(f"❌ Error clearing OTP: {e}")
        return False


def cleanup_expired_otps():
    """Remove expired OTPs (cleanup job)"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            DELETE FROM otp_codes 
            WHERE expires_at < CURRENT_TIMESTAMP
        ''')
        
        deleted = cursor.rowcount
        conn.commit()
        conn.close()
        
        print(f"✅ Cleaned up {deleted} expired OTPs")
        return deleted
    
    except Exception as e:
        print(f"❌ Error cleaning up OTPs: {e}")
        return 0


# Test function
if __name__ == "__main__":
    print("\n" + "="*60)
    print("🧪 OTP SERVICE TEST")
    print("="*60 + "\n")
    
    # Initialize
    init_otp_table()
    
    # Test email
    test_email = "test@example.com"
    
    # Generate OTP
    otp = generate_otp()
    
    # Save OTP
    if save_otp(test_email, otp, valid_minutes=10):
        print("✅ OTP saved successfully")
    
    # Verify OTP
    if verify_otp(test_email, otp):
        print("✅ OTP verified successfully")
    else:
        print("❌ OTP verification failed")
    
    # Try verifying again (should fail - already used)
    if verify_otp(test_email, otp):
        print("❌ Should have failed - OTP already used")
    else:
        print("✅ Correctly rejected used OTP")
    
    print("\n" + "="*60 + "\n")