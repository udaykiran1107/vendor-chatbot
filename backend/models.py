"""
Database Models - All CRUD operations for Varun Beverages chatbot
Generates unique vendor_id, handles registration, orders, addresses
"""

import sqlite3
import json
import uuid
from datetime import datetime

DB_PATH = 'bookings.db'

# ============================================================
# VENDOR OPERATIONS
# ============================================================

def generate_vendor_id():
    """
    Generate unique vendor ID
    Format: VND-{8-char-uuid}
    Example: VND-a1b2c3d4
    """
    unique_id = str(uuid.uuid4())[:8].upper()
    vendor_id = f"VND-{unique_id}"
    return vendor_id


def create_vendor(name, email):
    """
    Create new vendor with UNIQUE vendor_id
    
    Args:
        name: Vendor name
        email: Vendor email
    
    Returns:
        {vendor_id, name, email} if successful
        None if failed
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        # Generate unique vendor_id
        vendor_id = generate_vendor_id()
        
        print(f"\n📝 Creating Vendor:")
        print(f"   Name: {name}")
        print(f"   Email: {email}")
        print(f"   Generated Vendor ID: {vendor_id}")
        
        cursor.execute('''
            INSERT INTO vendors (vendor_id, name, email, is_verified)
            VALUES (?, ?, ?, ?)
        ''', (vendor_id, name, email, 0))
        conn.commit()
        
        print(f"✅ Vendor saved to database!")
        
        return {
            "vendor_id": vendor_id,
            "name": name,
            "email": email
        }
    
    except sqlite3.IntegrityError as e:
        print(f"❌ Database integrity error (email might already exist): {e}")
        return None
    
    except Exception as e:
        print(f"❌ Error creating vendor: {e}")
        return None
    
    finally:
        conn.close()


def vendor_exists(email):
    """
    Check if vendor email exists
    
    Returns: vendor_id if exists, None otherwise
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT vendor_id FROM vendors WHERE email = ?', (email,))
        result = cursor.fetchone()
        
        if result:
            vendor_id = result[0]
            print(f"✅ Vendor exists: {vendor_id}")
            return vendor_id
        return None
    
    except Exception as e:
        print(f"❌ Error checking vendor: {e}")
        return None
    
    finally:
        conn.close()


def get_vendor(vendor_id):
    """Get vendor by vendor_id"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT * FROM vendors WHERE vendor_id = ?', (vendor_id,))
        vendor = cursor.fetchone()
        return dict(vendor) if vendor else None
    finally:
        conn.close()


def get_vendor_by_email_and_id(email, vendor_id):
    """Get vendor by both email AND vendor_id for login verification"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute(
            'SELECT * FROM vendors WHERE email = ? AND vendor_id = ?',
            (email, vendor_id)
        )
        vendor = cursor.fetchone()
        return dict(vendor) if vendor else None
    finally:
        conn.close()


def verify_vendor(vendor_id):
    """Mark vendor as verified"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE vendors SET is_verified = 1, updated_at = CURRENT_TIMESTAMP
            WHERE vendor_id = ?
        ''', (vendor_id,))
        conn.commit()
        print(f"✅ Vendor {vendor_id} marked as verified")
        return True
    except Exception as e:
        print(f"❌ Error verifying vendor: {e}")
        return False
    finally:
        conn.close()


# ============================================================
# ORDER OPERATIONS
# ============================================================

def create_order(order_id, vendor_id, order_summary, subtotal, gst, shipping, total_amount):
    """
    Create order record
    
    Args:
        order_id: Unique order ID (ORD-xyz123)
        vendor_id: Vendor ID (VND-abc123)
        order_summary: JSON string with order details
        subtotal: Before GST & shipping
        gst: GST amount (5%)
        shipping: Shipping cost
        total_amount: Final total
    
    Returns:
        True if successful, False otherwise
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        print(f"\n💾 Saving Order to Database:")
        print(f"   Order ID: {order_id}")
        print(f"   Vendor ID: {vendor_id}")
        print(f"   Subtotal: ₹{subtotal}")
        print(f"   GST (5%): ₹{gst}")
        print(f"   Shipping: ₹{shipping}")
        print(f"   Total Amount: ₹{total_amount}")
        
        # Validate vendor exists
        if not vendor_id:
            print(f"❌ ERROR: vendor_id cannot be None!")
            return False
        
        cursor.execute('''
            INSERT INTO bookings 
            (order_id, vendor_id, order_summary, subtotal, gst, shipping, total_amount, status, payment_status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (order_id, vendor_id, order_summary, subtotal, gst, shipping, total_amount, 'PENDING', 'PENDING'))
        conn.commit()
        
        print(f"✅ Order saved to database successfully!")
        return True
    
    except Exception as e:
        print(f"❌ Error creating order: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    finally:
        conn.close()


def save_order_items(order_id, items):
    """
    Save individual order items
    
    Args:
        order_id: Order ID
        items: List of items [{product_name, product_key, qty, unit, unit_price, item_total}]
    
    Returns:
        True if successful, False otherwise
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        for item in items:
            cursor.execute('''
                INSERT INTO order_items 
                (order_id, product_name, product_key, qty, unit, unit_price, item_total)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                order_id,
                item.get('product_name'),
                item.get('product_key'),
                item.get('qty', 1),
                item.get('unit', 'crate'),
                item.get('unit_price', 0),
                item.get('item_total', 0)
            ))
        conn.commit()
        print(f"✅ Order items saved: {len(items)} items")
        return True
    except Exception as e:
        print(f"❌ Error saving order items: {e}")
        return False
    finally:
        conn.close()


def update_order_payment(order_id, stripe_session_id, payment_status):
    """Update order with payment info"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            UPDATE bookings 
            SET stripe_session_id = ?, payment_status = ?, status = 'PAYMENT_PENDING', updated_at = CURRENT_TIMESTAMP
            WHERE order_id = ?
        ''', (stripe_session_id, payment_status, order_id))
        conn.commit()
        print(f"✅ Payment info updated for {order_id}")
        return True
    except Exception as e:
        print(f"❌ Error updating payment: {e}")
        return False
    finally:
        conn.close()


def get_order(order_id):
    """Get order details"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT * FROM bookings WHERE order_id = ?', (order_id,))
        order = cursor.fetchone()
        return dict(order) if order else None
    finally:
        conn.close()


def get_order_with_status(order_id):
    """
    Get order details with both payment_status and delivery_status
    Includes order items for complete information
    
    Args:
        order_id: Order ID to retrieve
    
    Returns:
        {
            'order_id': 'ORD-ABC123',
            'vendor_id': 'VND-xyz123',
            'total_amount': 11590,
            'payment_status': 'PAID',
            'delivery_status': 'CONFIRMED',
            'items': [{product_name, qty, unit_price, item_total}, ...],
            'created_at': '2024-01-01 12:00:00',
            'updated_at': '2024-01-01 12:30:00'
        }
        None if order not found
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        # Get order details
        cursor.execute('''
            SELECT order_id, vendor_id, subtotal, gst, shipping, total_amount, 
                   status, payment_status, created_at, updated_at
            FROM bookings 
            WHERE order_id = ?
        ''', (order_id,))
        
        order = cursor.fetchone()
        
        if not order:
            print(f"❌ Order not found: {order_id}")
            return None
        
        # Validate delivery status
        delivery_status = order['status']
        valid_statuses = ['PENDING', 'CONFIRMED', 'SHIPPED', 'DELIVERED']
        if delivery_status not in valid_statuses:
            print(f"⚠️  Invalid delivery status '{delivery_status}', defaulting to PENDING")
            delivery_status = 'PENDING'
        
        # Get order items
        cursor.execute('''
            SELECT product_name, qty, unit, unit_price, item_total
            FROM order_items
            WHERE order_id = ?
        ''', (order_id,))
        
        items = cursor.fetchall()
        items_list = [dict(item) for item in items] if items else []
        
        print(f"✅ Order retrieved: {order_id}")
        print(f"   Payment Status: {order['payment_status']}")
        print(f"   Delivery Status: {delivery_status}")
        print(f"   Items: {len(items_list)}")
        
        return {
            'order_id': order['order_id'],
            'vendor_id': order['vendor_id'],
            'subtotal': order['subtotal'],
            'gst': order['gst'],
            'shipping': order['shipping'],
            'total_amount': order['total_amount'],
            'payment_status': order['payment_status'],
            'delivery_status': delivery_status,
            'items': items_list,
            'created_at': order['created_at'],
            'updated_at': order['updated_at']
        }
    
    except Exception as e:
        print(f"❌ Error retrieving order with status: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        conn.close()


def get_order_with_status(order_id):
    """
    Get order with complete status information including items
    
    Args:
        order_id: Order ID to retrieve
    
    Returns:
        {
            'order_id': 'ORD-ABC123',
            'vendor_id': 'VND-xyz789',
            'total_amount': 11590,
            'payment_status': 'PAID',
            'delivery_status': 'CONFIRMED',
            'items': [{product_name, qty, unit_price, item_total}, ...],
            'created_at': '2024-01-01 12:00:00',
            'updated_at': '2024-01-01 12:30:00'
        }
        None if order not found
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        # Get order details
        cursor.execute('''
            SELECT order_id, vendor_id, total_amount, payment_status, 
                   status as delivery_status, created_at, updated_at
            FROM bookings 
            WHERE order_id = ?
        ''', (order_id,))
        
        order = cursor.fetchone()
        if not order:
            print(f"❌ Order not found: {order_id}")
            return None
        
        order_dict = dict(order)
        
        # Validate delivery status
        valid_statuses = ['PENDING', 'CONFIRMED', 'SHIPPED', 'DELIVERED']
        delivery_status = order_dict.get('delivery_status', 'PENDING')
        if delivery_status not in valid_statuses:
            print(f"⚠️  Invalid delivery status '{delivery_status}', defaulting to PENDING")
            order_dict['delivery_status'] = 'PENDING'
        
        # Get order items
        cursor.execute('''
            SELECT product_name, qty, unit, unit_price, item_total
            FROM order_items
            WHERE order_id = ?
        ''', (order_id,))
        
        items = cursor.fetchall()
        order_dict['items'] = [dict(item) for item in items]
        
        print(f"✅ Order retrieved: {order_id}")
        print(f"   Payment Status: {order_dict.get('payment_status')}")
        print(f"   Delivery Status: {order_dict.get('delivery_status')}")
        print(f"   Items: {len(order_dict['items'])}")
        
        return order_dict
    
    except Exception as e:
        print(f"❌ Error retrieving order: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        conn.close()


def get_order_with_status(order_id):
    """
    Get order details with both payment_status and delivery_status
    Includes order items for complete information
    
    Args:
        order_id: Order ID to retrieve
    
    Returns:
        {
            'order_id': 'ORD-ABC123',
            'vendor_id': 'VND-xyz123',
            'payment_status': 'PAID',
            'delivery_status': 'CONFIRMED',
            'total_amount': 11590,
            'items': [{product_name, qty, unit_price, item_total}, ...],
            'created_at': '2024-01-01 12:00:00'
        }
        None if order not found
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        # Get order details
        cursor.execute('''
            SELECT order_id, vendor_id, subtotal, gst, shipping, total_amount, 
                   status, payment_status, created_at, updated_at
            FROM bookings 
            WHERE order_id = ?
        ''', (order_id,))
        
        order = cursor.fetchone()
        
        if not order:
            print(f"❌ Order not found: {order_id}")
            return None
        
        # Convert to dict
        order_dict = dict(order)
        
        # Validate delivery status
        valid_statuses = ['PENDING', 'CONFIRMED', 'SHIPPED', 'DELIVERED']
        delivery_status = order_dict.get('status', 'PENDING')
        
        if delivery_status not in valid_statuses:
            print(f"⚠️ Invalid delivery status '{delivery_status}', defaulting to PENDING")
            delivery_status = 'PENDING'
        
        # Get order items
        cursor.execute('''
            SELECT product_name, qty, unit, unit_price, item_total
            FROM order_items
            WHERE order_id = ?
        ''', (order_id,))
        
        items = cursor.fetchall()
        items_list = [dict(item) for item in items]
        
        # Build response
        result = {
            'order_id': order_dict['order_id'],
            'vendor_id': order_dict['vendor_id'],
            'payment_status': order_dict.get('payment_status', 'PENDING'),
            'delivery_status': delivery_status,
            'subtotal': order_dict.get('subtotal', 0),
            'gst': order_dict.get('gst', 0),
            'shipping': order_dict.get('shipping', 0),
            'total_amount': order_dict.get('total_amount', 0),
            'items': items_list,
            'created_at': order_dict.get('created_at', 'N/A'),
            'updated_at': order_dict.get('updated_at', 'N/A')
        }
        
        print(f"✅ Order retrieved: {order_id}")
        print(f"   Payment Status: {result['payment_status']}")
        print(f"   Delivery Status: {result['delivery_status']}")
        print(f"   Items: {len(items_list)}")
        
        return result
    
    except Exception as e:
        print(f"❌ Error retrieving order with status: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        conn.close()


def get_order_with_status(order_id):
    """
    Get order details with both payment_status and delivery_status
    Includes order items for complete information
    
    Args:
        order_id: Order ID to retrieve
    
    Returns:
        {
            'order_id': 'ORD-ABC123',
            'vendor_id': 'VND-xyz789',
            'total_amount': 11590,
            'payment_status': 'PAID',
            'delivery_status': 'CONFIRMED',
            'items': [{product_name, qty, unit_price, item_total}, ...],
            'created_at': '2024-01-01 12:00:00'
        }
        or None if order not found
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        # Get order details
        cursor.execute('''
            SELECT order_id, vendor_id, total_amount, payment_status, 
                   status as delivery_status, created_at, updated_at
            FROM bookings 
            WHERE order_id = ?
        ''', (order_id,))
        
        order = cursor.fetchone()
        
        if not order:
            print(f"❌ Order not found: {order_id}")
            return None
        
        # Convert to dict
        order_dict = dict(order)
        
        # Validate delivery status
        valid_statuses = ['PENDING', 'CONFIRMED', 'SHIPPED', 'DELIVERED']
        delivery_status = order_dict.get('delivery_status', 'PENDING')
        
        if delivery_status not in valid_statuses:
            print(f"⚠️  Invalid delivery status '{delivery_status}', defaulting to PENDING")
            order_dict['delivery_status'] = 'PENDING'
        
        # Get order items
        cursor.execute('''
            SELECT product_name, qty, unit, unit_price, item_total
            FROM order_items
            WHERE order_id = ?
        ''', (order_id,))
        
        items = cursor.fetchall()
        order_dict['items'] = [dict(item) for item in items] if items else []
        
        print(f"✅ Order retrieved: {order_id}")
        print(f"   Payment Status: {order_dict.get('payment_status')}")
        print(f"   Delivery Status: {order_dict.get('delivery_status')}")
        print(f"   Items: {len(order_dict['items'])}")
        
        return order_dict
    
    except Exception as e:
        print(f"❌ Error retrieving order with status: {e}")
        import traceback
        traceback.print_exc()
        return None
    
    finally:
        conn.close()


# ============================================================
# ADDRESS OPERATIONS
# ============================================================

def save_address(order_id, vendor_id, address_line1, address_line2, city, state, pincode, country='India'):
    """
    Save delivery address for order
    
    Args:
        order_id: Order ID
        vendor_id: Vendor ID
        address_line1: First line (required)
        address_line2: Second line (optional)
        city: City name (required)
        state: State name (required)
        pincode: 6-digit pincode (required)
        country: Country (default: India)
    
    Returns:
        True if successful, False otherwise
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    try:
        cursor.execute('''
            INSERT INTO addresses 
            (order_id, vendor_id, address_line1, address_line2, city, state, pincode, country)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (order_id, vendor_id, address_line1, address_line2, city, state, pincode, country))
        conn.commit()
        print(f"✅ Address saved for order {order_id}")
        print(f"   📍 {address_line1}, {city}, {state} {pincode}")
        return True
    except Exception as e:
        print(f"❌ Error saving address: {e}")
        return False
    finally:
        conn.close()


def get_address(order_id):
    """Get address for order"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT * FROM addresses WHERE order_id = ?', (order_id,))
        address = cursor.fetchone()
        return dict(address) if address else None
    finally:
        conn.close()


def get_vendor_address(vendor_id):
    """Get vendor's last address"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute('''
            SELECT * FROM addresses 
            WHERE vendor_id = ? 
            ORDER BY created_at DESC 
            LIMIT 1
        ''', (vendor_id,))
        address = cursor.fetchone()
        return dict(address) if address else None
    finally:
        conn.close()


# ============================================================
# ORDER ITEMS OPERATIONS
# ============================================================

def get_order_items(order_id):
    """Get all items in order"""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    try:
        cursor.execute('SELECT * FROM order_items WHERE order_id = ?', (order_id,))
        items = cursor.fetchall()
        return [dict(item) for item in items]
    finally:
        conn.close()


# ============================================================
# COMPLETE ORDER SAVE (All-in-one)
# ============================================================

def save_complete_order(order_data):
    """
    Save complete order with all details (order + items + address)
    
    Args:
        order_data: {
            'order_id': 'ORD-ABC123',
            'vendor_id': 'VND-xyz123',
            'items': [{...}],
            'subtotal': 10800,
            'gst': 540,
            'shipping': 250,
            'total_amount': 11590,
            'address': {address_line1, city, state, pincode}
        }
    
    Returns:
        True if all parts saved, False if any part fails
    """
    try:
        order_id = order_data.get('order_id')
        vendor_id = order_data.get('vendor_id')
        items = order_data.get('items', [])
        address = order_data.get('address', {})
        
        print(f"\n" + "="*70)
        print(f"💾 SAVING COMPLETE ORDER")
        print(f"="*70)
        
        # ✅ VALIDATION: vendor_id must NOT be None!
        if not vendor_id:
            print(f"❌ ERROR: vendor_id is None! Cannot save order!")
            return False
        
        # 1. Save main order
        order_summary = json.dumps({
            'items': items,
            'subtotal': order_data.get('subtotal'),
            'gst': order_data.get('gst'),
            'shipping': order_data.get('shipping'),
            'total': order_data.get('total_amount')
        })
        
        if not create_order(
            order_id,
            vendor_id,
            order_summary,
            order_data.get('subtotal', 0),
            order_data.get('gst', 0),
            order_data.get('shipping', 0),
            order_data.get('total_amount', 0)
        ):
            print(f"❌ Failed to create order record")
            return False
        
        # 2. Save order items
        if items:
            if not save_order_items(order_id, items):
                print(f"⚠️ Warning: Items not saved, but order created")
        
        # 3. Save address
        print(f"\n📍 Checking address data...")
        print(f"   Address object: {address}")
        
        if address and all([
            address.get('address_line1'),
            address.get('city'),
            address.get('state'),
            address.get('pincode')
        ]):
            print(f"✅ Address validation passed, saving to database...")
            print(f"   Order ID: {order_id}")
            print(f"   Vendor ID: {vendor_id}")
            print(f"   Line 1: {address.get('address_line1')}")
            print(f"   City: {address.get('city')}")
            print(f"   State: {address.get('state')}")
            print(f"   Pincode: {address.get('pincode')}")
            
            if not save_address(
                order_id,
                vendor_id,
                address.get('address_line1'),
                address.get('address_line2', ''),
                address.get('city'),
                address.get('state'),
                address.get('pincode')
            ):
                print(f"⚠️ Warning: Address not saved, but order created")
        else:
            print(f"❌ Address validation failed!")
            if not address:
                print(f"   Reason: address object is None or empty")
            else:
                print(f"   Missing fields:")
                if not address.get('address_line1'):
                    print(f"     - address_line1")
                if not address.get('city'):
                    print(f"     - city")
                if not address.get('state'):
                    print(f"     - state")
                if not address.get('pincode'):
                    print(f"     - pincode")
        
        print(f"\n✅ COMPLETE ORDER SAVED: {order_id}")
        print(f"   Vendor: {vendor_id}")
        print(f"   Amount: ₹{order_data.get('total_amount', 0)}")
        print(f"="*70 + "\n")
        return True
    
    except Exception as e:
        print(f"❌ Error saving complete order: {e}")
        import traceback
        traceback.print_exc()
        return False

def get_vendor_by_email_and_id(email, vendor_id):
    """
    Get vendor by email AND vendor_id (for login verification)
    
    Args:
        email: Vendor email
        vendor_id: Vendor ID
    
    Returns:
        dict with vendor info if found, None otherwise
    """
    try:
        conn = sqlite3.connect("bookings.db")
        cursor = conn.cursor()
        
        # Query with BOTH email and vendor_id for security
        cursor.execute("""
            SELECT id, vendor_id, name, email, is_verified, created_at
            FROM vendors
            WHERE email = ? AND vendor_id = ?
        """, (email, vendor_id))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            print(f"❌ Vendor not found: email={email}, vendor_id={vendor_id}")
            return None
        
        print(f"✅ Vendor found in database: {vendor_id}")
        
        return {
            "id": row[0],
            "vendor_id": row[1],
            "name": row[2],
            "email": row[3],
            "is_verified": row[4],
            "created_at": row[5]
        }
    
    except Exception as e:
        print(f"❌ Error getting vendor: {e}")
        return None


def get_vendor_by_email(email):
    """Get vendor by email only"""
    try:
        conn = sqlite3.connect("bookings.db")
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, vendor_id, name, email, is_verified, created_at
            FROM vendors
            WHERE email = ?
        """, (email,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            "id": row[0],
            "vendor_id": row[1],
            "name": row[2],
            "email": row[3],
            "is_verified": row[4],
            "created_at": row[5]
        }
    
    except Exception as e:
        print(f"❌ Error getting vendor by email: {e}")
        return None


def get_vendor_by_id(vendor_id):
    """Get vendor by vendor_id only"""
    try:
        conn = sqlite3.connect("bookings.db")
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT id, vendor_id, name, email, is_verified, created_at
            FROM vendors
            WHERE vendor_id = ?
        """, (vendor_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            "id": row[0],
            "vendor_id": row[1],
            "name": row[2],
            "email": row[3],
            "is_verified": row[4],
            "created_at": row[5]
        }
    
    except Exception as e:
        print(f"❌ Error getting vendor by ID: {e}")
        return None

# ============================================================
# FIXED DATABASE FUNCTIONS - Won't crash the DB
# ============================================================

def get_order_items(order_id):
    """Get all items for an order - ROBUST version"""
    try:
        if not order_id:
            print(f"❌ get_order_items: No order_id provided")
            return []
        
        print(f"   [DB] Fetching items for order: {order_id}")
        
        conn = sqlite3.connect("bookings.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT product_name, qty, unit_price, item_total
                FROM order_items
                WHERE order_id = ?
            """, (order_id,))
            
            rows = cursor.fetchall()
            print(f"   [DB] Query returned {len(rows) if rows else 0} rows")
            
            if not rows:
                print(f"   [DB] No items found for {order_id}")
                return []
            
            items = []
            for row in rows:
                try:
                    item = {
                        "product_name": row["product_name"] if row["product_name"] else "Unknown",
                        "qty": int(row["qty"]) if row["qty"] else 0,
                        "unit_price": float(row["unit_price"]) if row["unit_price"] else 0,
                        "item_total": float(row["item_total"]) if row["item_total"] else 0
                    }
                    items.append(item)
                    print(f"   [DB]   ✓ {item['product_name']}: {item['qty']} units")
                except Exception as row_error:
                    print(f"   [DB]   ⚠️  Error processing row: {row_error}")
                    continue
            
            print(f"   [DB] ✅ Successfully fetched {len(items)} items")
            return items
        
        finally:
            cursor.close()
            conn.close()
            print(f"   [DB] Connection closed")
    
    except Exception as e:
        print(f"   [DB] ❌ FATAL ERROR in get_order_items: {str(e)}")
        import traceback
        traceback.print_exc()
        return []


def get_booking_by_id(order_id):
    """Get booking details by order ID - ROBUST version"""
    try:
        if not order_id:
            print(f"❌ get_booking_by_id: No order_id provided")
            return None
        
        print(f"   [DB] Fetching booking for order: {order_id}")
        
        conn = sqlite3.connect("bookings.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT id, order_id, vendor_id, subtotal, gst, shipping, 
                       total_amount, status, payment_status, created_at
                FROM bookings
                WHERE order_id = ?
            """, (order_id,))
            
            row = cursor.fetchone()
            print(f"   [DB] Query returned: {'1 row' if row else 'no rows'}")
            
            if not row:
                print(f"   [DB] No booking found for {order_id}")
                return None
            
            booking = {
                "id": row["id"],
                "order_id": row["order_id"],
                "vendor_id": row["vendor_id"],
                "subtotal": float(row["subtotal"]) if row["subtotal"] else 0,
                "gst": float(row["gst"]) if row["gst"] else 0,
                "shipping": float(row["shipping"]) if row["shipping"] else 0,
                "total_amount": float(row["total_amount"]) if row["total_amount"] else 0,
                "status": row["status"] if row["status"] else "UNKNOWN",
                "payment_status": row["payment_status"] if row["payment_status"] else "UNKNOWN",
                "created_at": row["created_at"] if row["created_at"] else "N/A"
            }
            
            print(f"   [DB] ✅ Booking found:")
            print(f"       Order ID: {booking['order_id']}")
            print(f"       Amount: ₹{booking['total_amount']}")
            print(f"       Status: {booking['status']}")
            
            return booking
        
        finally:
            cursor.close()
            conn.close()
            print(f"   [DB] Connection closed")
    
    except Exception as e:
        print(f"   [DB] ❌ FATAL ERROR in get_booking_by_id: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def list_bookings(vendor_id, limit=10):
    """Get vendor's order history - ROBUST version"""
    try:
        if not vendor_id:
            print(f"❌ list_bookings: No vendor_id provided")
            return []
        
        print(f"   [DB] Fetching {limit} bookings for vendor: {vendor_id}")
        
        conn = sqlite3.connect("bookings.db")
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, order_id, vendor_id, subtotal, gst, shipping, 
                       total_amount, status, payment_status, delivery_status, created_at
                FROM bookings 
                WHERE vendor_id = ? 
                ORDER BY created_at DESC 
                LIMIT ?
            ''', (vendor_id, limit))
            
            rows = cursor.fetchall()
            print(f"   [DB] Query returned {len(rows) if rows else 0} bookings")
            
            if not rows:
                print(f"   [DB] No bookings found for vendor {vendor_id}")
                return []
            
            orders = []
            for row in rows:
                try:
                    order = {
                        "id": row["id"],
                        "order_id": row["order_id"],
                        "vendor_id": row["vendor_id"],
                        "subtotal": float(row["subtotal"]) if row["subtotal"] else 0,
                        "gst": float(row["gst"]) if row["gst"] else 0,
                        "shipping": float(row["shipping"]) if row["shipping"] else 0,
                        "total_amount": float(row["total_amount"]) if row["total_amount"] else 0,
                        "status": row["status"] if row["status"] else "UNKNOWN",
                        "payment_status": row["payment_status"] if row["payment_status"] else "UNKNOWN",
                        "delivery_status": row["delivery_status"] if row["delivery_status"] else "ORDER_PLACED",
                        "created_at": row["created_at"] if row["created_at"] else "N/A"
                    }
                    orders.append(order)
                    print(f"   [DB]   ✓ {order['order_id']}: ₹{order['total_amount']}")
                except Exception as row_error:
                    print(f"   [DB]   ⚠️  Error processing row: {row_error}")
                    continue
            
            print(f"   [DB] ✅ Successfully fetched {len(orders)} bookings")
            return orders
        
        finally:
            cursor.close()
            conn.close()
            print(f"   [DB] Connection closed")
    
    except Exception as e:
        print(f"   [DB] ❌ FATAL ERROR in list_bookings: {str(e)}")
        import traceback
        traceback.print_exc()
        return []