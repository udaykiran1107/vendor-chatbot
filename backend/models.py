import sqlite3
import string
import random
from db_init import DB_PATH

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def generate_verification_code():
    """Generate a 6-digit verification code"""
    return ''.join(random.choices(string.digits, k=6))

def vendor_exists(email):
    """Check if vendor exists by email"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT vendor_id FROM vendors WHERE email = ?', (email,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else None

def create_vendor(name, email):
    """Create new vendor and send verification code"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT vendor_id FROM vendors WHERE email = ?', (email,))
    existing = cursor.fetchone()
    
    if existing:
        conn.close()
        return {'status': 'existing', 'vendor_id': existing[0], 'message': 'Vendor already exists'}
    
    verification_code = generate_verification_code()
    vendor_id = f"VD{random.randint(10000, 99999)}"
    
    try:
        cursor.execute('''
            INSERT INTO vendors (vendor_id, name, email, verification_code, is_verified)
            VALUES (?, ?, ?, ?, 0)
        ''', (vendor_id, name, email, verification_code))
        conn.commit()
        conn.close()
        
        return {
            'status': 'success',
            'vendor_id': vendor_id,
            'verification_code': verification_code,
            'message': 'Verification code sent to email'
        }
    except sqlite3.IntegrityError:
        conn.close()
        return {'status': 'error', 'message': 'Email already registered'}
def get_best_selling_products(category=None, limit=5):
    # Optionally filter bookings by category, aggregate by product name, order by total qty
    import sqlite3
    conn = sqlite3.connect('bookings.db')
    cursor = conn.cursor()
    sql = "SELECT product_name, SUM(qty) as total_qty FROM bookings"
    if category:
        sql += " WHERE category=?"
    sql += " GROUP BY product_name ORDER BY total_qty DESC LIMIT ?;"
    if category:
        cursor.execute(sql, (category, limit))
    else:
        cursor.execute(sql, (limit,))
    result = cursor.fetchall()
    conn.close()
    return [{"product_name": row[0], "total": row[1]} for row in result]

def verify_vendor(email, verification_code):
    """Verify vendor with code"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT vendor_id, verification_code FROM vendors WHERE email = ?
    ''', (email,))
    result = cursor.fetchone()
    
    if not result:
        conn.close()
        return {'status': 'error', 'message': 'Vendor not found'}
    
    if result['verification_code'] != verification_code:
        conn.close()
        return {'status': 'error', 'message': 'Invalid verification code'}
    
    cursor.execute('''
        UPDATE vendors SET is_verified = 1, verification_code = NULL 
        WHERE email = ?
    ''', (email,))
    conn.commit()
    conn.close()
    
    return {
        'status': 'success',
        'vendor_id': result['vendor_id'],
        'message': 'Email verified successfully'
    }

def get_vendor_by_email_and_id(email, vendor_id):
    """Get vendor by email and vendor_id for existing login"""
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT vendor_id, name, email, is_verified FROM vendors 
        WHERE email = ? AND vendor_id = ? AND is_verified = 1
    ''', (email, vendor_id))
    
    result = cursor.fetchone()
    conn.close()
    
    return result if result else None

def get_vendor(vendor_id):
    """Get vendor info"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT vendor_id, name, email, is_verified FROM vendors WHERE vendor_id = ?', (vendor_id,))
    result = cursor.fetchone()
    conn.close()
    return dict(result) if result else None

def save_booking(vendor_id, product_name, product_url, qty):
    """Save a booking"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO bookings (vendor_id, product_name, product_url, qty)
        VALUES (?, ?, ?, ?)
    ''', (vendor_id, product_name, product_url, qty))
    conn.commit()
    conn.close()

def list_bookings(vendor_id):
    """List all bookings for a vendor"""
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''
        SELECT product_name, qty, created_at FROM bookings 
        WHERE vendor_id = ? 
        ORDER BY created_at DESC
    ''', (vendor_id,))
    
    bookings = [dict(row) for row in cursor.fetchall()]
    conn.close()
    return bookings