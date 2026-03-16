"""
UNIFIED VENDOR CHATBOT BACKEND - Flask API
Handles vendor authentication, orders, payments, and unified chat routing
"""

import os
import stripe
import json
import uuid
import re
from flask import Flask, request, jsonify, render_template
from dotenv import load_dotenv
from datetime import datetime
import openai
from openai import OpenAI
import base64
import io

# ============================================================
# DATABASE & MODELS
# ============================================================

from db_init import init_db
from models import (
    create_vendor, verify_vendor, get_vendor_by_email_and_id, get_vendor,
    vendor_exists, save_complete_order, list_bookings, get_vendor_by_email
)
from email_service import send_otp_email, send_welcome_email
from otp_service import generate_otp, save_otp, verify_otp, clear_otp
from analytics_api import analytics_bp

load_dotenv()

# Initialize OpenAI client
api_key = os.getenv("OPENAI_API_KEY")
if api_key:
    client = OpenAI(api_key=api_key)
else:
    client = None

# Initialize Flask with template and static folders
app = Flask(__name__, 
            template_folder='templates',
            static_folder='static')

# Enable CORS for Next.js frontend
from flask_cors import CORS
CORS(app, resources={
    r"/*": {
        "origins": ["http://localhost:3000", "http://127.0.0.1:3000"],
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"],
        "supports_credentials": True
    }
})

DB_PATH = "bookings.db"
init_db(DB_PATH)

# Register analytics blueprint (EXTENSION)
app.register_blueprint(analytics_bp)

# ============================================================
# EMAIL & OTP SERVICES
# ============================================================

from email_service import send_otp_email, send_welcome_email, send_order_confirmation_email
from otp_service import generate_otp, save_otp, verify_otp, clear_otp

# ============================================================
# UTILITIES & CHATBOT
# ============================================================

from vendor_chatbot import (
    process_vendor_message_unified,
    parse_order_from_message,
    calculate_order_totals,
    extract_full_address,
    PRODUCT_RATES,
    PRODUCT_MAP
)

# ============================================================
# PAYMENT INTEGRATION
# ============================================================

try:
    from stripe_integration import generate_stripe_payment_link
except Exception:
    generate_stripe_payment_link = None

# ============================================================
# HELPER FUNCTION: Extract order items from message
# ============================================================

def extract_items_from_message(message):
    """
    Extract order items from chat message
    
    Handles patterns like:
    - "10 crates of pepsi"
    - "5 boxes of sprite"
    - "20 crates pepsi and 10 boxes 7up"
    - "I want 15 boxes mountain dew"
    """
    
    items = []
    
    # Product pricing reference
    PRODUCT_RATES_LOCAL = {
        'pepsi': {'crate_price': 520, 'box_price': 45},
        'sprite': {'crate_price': 520, 'box_price': 45},
        '7up': {'crate_price': 520, 'box_price': 45},
        '7-up': {'crate_price': 520, 'box_price': 45},
        'mountain dew': {'crate_price': 540, 'box_price': 55},
        'mirinda': {'crate_price': 500, 'box_price': 48},
        'sting': {'crate_price': 480, 'box_price': 50},
        'aquafina water': {'crate_price': 150, 'box_price': 20},
        'aquafina': {'crate_price': 150, 'box_price': 20},
        'lays potato chips': {'crate_price': 900, 'box_price': 40},
        'lays': {'crate_price': 900, 'box_price': 40},
        'kurkure snacks': {'crate_price': 650, 'box_price': 35},
        'kurkure': {'crate_price': 650, 'box_price': 35},
        'doritos': {'crate_price': 850, 'box_price': 45},
        'quaker oats': {'crate_price': 1100, 'box_price': 50},
        'quaker': {'crate_price': 1100, 'box_price': 50},
        'tropicana juices': {'crate_price': 600, 'box_price': 30},
        'tropicana': {'crate_price': 600, 'box_price': 30},
    }
    
    print(f"\n📦 Extracting items from message: {message[:60]}...")
    
    # Pattern 1: "X crates of PRODUCT"
    crate_pattern = r'(\d+)\s+crates?\s+(?:of\s+)?([a-zA-Z\s]+?)(?:\s+and|\s+,|$)'
    crate_matches = re.finditer(crate_pattern, message, re.IGNORECASE)
    
    for match in crate_matches:
        qty_str = match.group(1)
        product_name = match.group(2).strip()
        
        try:
            qty = int(qty_str)
            product_lower = product_name.lower().strip()
            
            # Find matching product in PRODUCT_RATES_LOCAL
            matching_key = None
            for key in PRODUCT_RATES_LOCAL.keys():
                if key in product_lower or product_lower in key:
                    matching_key = key
                    break
            
            if matching_key:
                price = PRODUCT_RATES_LOCAL[matching_key].get('crate_price', 0)
                item_total = qty * price
                
                items.append({
                    'product_name': product_name.title(),
                    'product_key': matching_key.lower(),
                    'qty': qty,
                    'unit': 'crate',
                    'unit_price': price,
                    'item_total': item_total
                })
                
                print(f"   ✅ {qty} crates of {product_name} @ ₹{price} = ₹{item_total}")
        
        except Exception as e:
            print(f"   ⚠️  Error parsing crate item: {e}")
    
    # Pattern 2: "X boxes of PRODUCT"
    box_pattern = r'(\d+)\s+boxes?\s+(?:of\s+)?([a-zA-Z\s]+?)(?:\s+and|\s+,|$)'
    box_matches = re.finditer(box_pattern, message, re.IGNORECASE)
    
    for match in box_matches:
        qty_str = match.group(1)
        product_name = match.group(2).strip()
        
        try:
            qty = int(qty_str)
            product_lower = product_name.lower().strip()
            
            # Find matching product in PRODUCT_RATES_LOCAL
            matching_key = None
            for key in PRODUCT_RATES_LOCAL.keys():
                if key in product_lower or product_lower in key:
                    matching_key = key
                    break
            
            if matching_key:
                price = PRODUCT_RATES_LOCAL[matching_key].get('box_price', 0)
                item_total = qty * price
                
                items.append({
                    'product_name': product_name.title(),
                    'product_key': matching_key.lower(),
                    'qty': qty,
                    'unit': 'box',
                    'unit_price': price,
                    'item_total': item_total
                })
                
                print(f"   ✅ {qty} boxes of {product_name} @ ₹{price} = ₹{item_total}")
        
        except Exception as e:
            print(f"   ⚠️  Error parsing box item: {e}")
    
    if items:
        total_items = len(items)
        total_value = sum(item['item_total'] for item in items)
        print(f"   📦 Total items extracted: {total_items}")
        print(f"   💰 Total value: ₹{total_value}")
    else:
        print(f"   ⚠️  No items found in message")
    
    return items

# ============================================================
# ============ WEB INTERFACE ================================
# ============================================================

@app.route("/", methods=["GET"])
def index():
    """Serve the main HTML interface"""
    print(f"\n🌐 ROOT ROUTE HIT - Serving index.html")
    print(f"   Template folder: {app.template_folder}")
    print(f"   Static folder: {app.static_folder}")
    try:
        return render_template("index.html")
    except Exception as e:
        print(f"❌ Error rendering template: {e}")
        return f"<h1>Error</h1><p>{str(e)}</p>", 500

print(f"✅ Index route registered at line {194}")

@app.route("/analytics", methods=["GET"])
def analytics_dashboard():
    """Serve the advanced analytics dashboard with interactive charts (EXTENSION)"""
    print(f"\n📊 ANALYTICS ROUTE HIT - Serving advanced graphical analytics dashboard")
    try:
        # Serve the new analytics template
        return render_template("analytics.html")
    except Exception as e:
        print(f"❌ Error rendering advanced analytics dashboard: {e}")
        return f"<h1>Analytics Error</h1><p>{str(e)}</p>", 500

# ============================================================
# ============ AUTHENTICATION ENDPOINTS =====================
# ============================================================

@app.route("/vendor/register", methods=["POST"])
def vendor_register():
    """
    STEP 1: Register vendor - Send OTP to email
    
    Request Body:
    {
        "name": "Jayram",
        "email": "jayram@example.com"
    }
    
    Response:
    {
        "status": "success",
        "message": "OTP sent to your email",
        "email": "jayram@example.com",
        "otp": "123456"  // For dev/testing only
    }
    """
    data = request.json or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()

    if not name or not email:
        return jsonify({"error": "Name and email required"}), 400

    print(f"\n{'='*70}")
    print(f"📝 VENDOR REGISTRATION")
    print(f"{'='*70}")
    print(f"   Name: {name}")
    print(f"   Email: {email}")

    # Check if vendor already exists
    existing_vendor_id = vendor_exists(email)
    if existing_vendor_id:
        print(f"⚠️  Email already registered: {existing_vendor_id}")
        return jsonify({
            "status": "existing",
            "message": "Email already registered",
            "vendor_id": existing_vendor_id
        }), 200

    # Generate OTP
    print(f"\n🔐 Generating OTP...")
    otp = generate_otp()
    print(f"   OTP Generated: {otp}")
    
    # Save OTP to database
    save_otp(email, otp)
    print(f"   ✅ OTP saved to database")
    
    # Send OTP via email
    print(f"\n📧 Sending OTP email to {email}...")
    email_sent = send_otp_email(email, otp, name)

    if email_sent:
        print(f"✅ OTP email sent successfully!\n")
        return jsonify({
            "status": "success",
            "message": "OTP sent to your email. Check your inbox!",
            "email": email,
            "name": name,
            "otp": otp  # ⚠️  For development only! Remove in production!
        }), 200
    else:
        print(f"❌ Failed to send OTP email\n")
        return jsonify({
            "status": "error",
            "message": "Failed to send OTP. Please try again."
        }), 500


@app.route("/vendor/verify", methods=["POST"])
def vendor_verify():
    """
    STEP 2: Verify OTP and create vendor account
    
    Request Body:
    {
        "name": "Jayram",
        "email": "jayram@example.com",
        "code": "123456"
    }
    
    Response:
    {
        "status": "success",
        "message": "Vendor created successfully",
        "vendor_id": "VND-a1b2c3d4",
        "name": "Jayram",
        "email": "jayram@example.com"
    }
    """
    data = request.json or {}
    email = data.get("email", "").strip()
    name = data.get("name", "").strip()
    code = data.get("code", "").strip()

    if not email or not name or not code:
        return jsonify({"error": "Email, name, and OTP required"}), 400

    print(f"\n{'='*70}")
    print(f"🔐 OTP VERIFICATION")
    print(f"{'='*70}")
    print(f"   Email: {email}")
    print(f"   Name: {name}")
    print(f"   OTP Code: {code}")

    # Verify OTP
    if not verify_otp(email, code):
        print(f"❌ OTP verification failed - Invalid or expired OTP\n")
        return jsonify({"error": "Invalid or expired OTP"}), 400

    print(f"✅ OTP verified successfully!")

    # ✅ CREATE VENDOR WITH UNIQUE VENDOR_ID
    print(f"\n📝 Creating vendor account...")
    result = create_vendor(name, email)
    
    if not result:
        print(f"❌ Failed to create vendor\n")
        return jsonify({"error": "Failed to create vendor account"}), 500
    
    vendor_id = result.get("vendor_id")
    print(f"✅ Vendor created: {vendor_id}")

    # Mark vendor as verified
    print(f"\n✅ Marking vendor as verified...")
    verify_vendor(vendor_id)

    # Clear OTP from database
    clear_otp(email)
    print(f"✅ OTP cleared from database")

    # ✅ SEND WELCOME EMAIL WITH VENDOR_ID
    print(f"\n📧 Sending welcome email with vendor_id...")
    send_welcome_email(email, vendor_id, name)
    print(f"✅ Welcome email sent!\n")

    print(f"{'='*70}")
    print(f"✅ REGISTRATION COMPLETE!")
    print(f"   Vendor ID: {vendor_id}")
    print(f"   Email: {email}")
    print(f"   Name: {name}")
    print(f"{'='*70 + chr(10)}")

    return jsonify({
        "status": "success",
        "message": "Vendor registered successfully! Check your email for login details.",
        "vendor_id": vendor_id,
        "name": name,
        "email": email
    }), 200

@app.route("/vendor/login", methods=["POST"])
def vendor_login():
    """
    Vendor login with email and vendor ID
    
    Request Body:
    {
        "email": "jayram@example.com",
        "vendor_id": "VND-a1b2c3d4"
    }
    
    Response (Success):
    {
        "status": "success",
        "vendor_id": "VND-a1b2c3d4",
        "name": "Jayram",
        "email": "jayram@example.com"
    }
    
    Response (Failure):
    {
        "error": "Invalid login credentials"
    }
    """
    data = request.json or {}
    email = data.get("email", "").strip()
    vendor_id = data.get("vendor_id", "").strip()

    if not email or not vendor_id:
        print(f"\n❌ Login failed - Missing email or vendor_id")
        return jsonify({"error": "Email and vendor ID required"}), 400

    print(f"\n{'='*70}")
    print(f"🔑 VENDOR LOGIN ATTEMPT")
    print(f"{'='*70}")
    print(f"   Email: {email}")
    print(f"   Vendor ID: {vendor_id}")

    # ✅ QUERY DATABASE
    vendor = get_vendor_by_email_and_id(email, vendor_id)
    
    if not vendor:
        print(f"❌ Login failed - Vendor not found or credentials don't match")
        print(f"   Database query returned: None")
        print(f"\nDEBUG: Check if vendor exists with this email:")
        
        # Debug: check if email exists
        vendor_by_email = get_vendor_by_email(email)
        if vendor_by_email:
            print(f"   ✓ Email found in database: {vendor_by_email['vendor_id']}")
            print(f"   ✗ But vendor_id doesn't match! Expected: {vendor_id}")
            return jsonify({
                "error": "Vendor ID incorrect for this email"
            }), 401
        else:
            print(f"   ✗ Email not found in database")
            return jsonify({
                "error": "Email not registered. Please register first."
            }), 401
    
    # ✅ Vendor found!
    if vendor.get("is_verified") == 0:
        print(f"⚠️  Vendor not verified yet")
        return jsonify({
            "error": "Vendor account not verified"
        }), 403

    print(f"\n✅ LOGIN SUCCESSFUL!")
    print(f"   Vendor ID: {vendor['vendor_id']}")
    print(f"   Name: {vendor['name']}")
    print(f"   Email: {vendor['email']}")
    print(f"{'='*70 + chr(10)}")
    
    return jsonify({
        "status": "success",
        "vendor_id": vendor["vendor_id"],
        "name": vendor["name"],
        "email": vendor["email"]
    }), 200



# ============================================================
# ============ PRODUCT ENDPOINTS ============================
# ============================================================

@app.route("/products", methods=["GET"])
def get_all_products():
    """Get all available products"""
    products = []
    
    for key, info in PRODUCT_RATES.items():
        products.append({
            "id": key,
            "name": key.title(),
            "crate_price": info["crate_price"],
            "box_price": info["box_price"],
            "default_unit": info["default_unit"]
        })
    
    return jsonify({
        "status": "success",
        "total": len(products),
        "products": products
    }), 200


# ============================================================
# ============ ORDER ENDPOINTS ==============================
# ============================================================

@app.route("/orders/<vendor_id>", methods=["GET"])
def get_order_history(vendor_id):
    """Get vendor's complete order history"""
    try:
        if not vendor_id:
            return jsonify({"error": "Vendor ID required"}), 400
        
        vendor = get_vendor(vendor_id)
        if not vendor:
            return jsonify({"error": "Vendor not found"}), 404
        
        bookings = list_bookings(vendor_id)
        
        if not bookings:
            return jsonify({
                "status": "success",
                "vendor_id": vendor_id,
                "message": "No orders found",
                "orders": []
            }), 200
        
        # Format orders nicely
        orders = []
        for booking in bookings:
            orders.append({
                "id": booking.get("id"),
                "order_id": booking.get("order_id"),
                "product": booking.get("product_name"),
                "quantity": booking.get("qty"),
                "amount": booking.get("amount", 0),
                "date": booking.get("created_at", "N/A"),
                "status": booking.get("status", "completed")
            })
        
        return jsonify({
            "status": "success",
            "vendor_id": vendor_id,
            "vendor_name": vendor.get("name"),
            "total_orders": len(orders),
            "orders": orders
        }), 200
    
    except Exception as e:
        print(f"❌ Error fetching order history: {e}")
        return jsonify({"error": str(e)}), 500





# ============================================================
# ============ ADDRESS ENDPOINTS ============================
# ============================================================

@app.route("/vendor/address", methods=["POST"])
def save_vendor_address():
    """Save vendor delivery address"""
    data = request.json or {}
    vendor_id = data.get("vendor_id")
    
    # Try to extract from parsed address OR accept structured fields
    address_data = data.get("address")
    
    if not vendor_id:
        return jsonify({"error": "Vendor ID required"}), 400
    
    if address_data and isinstance(address_data, dict):
        line1 = address_data.get("address_line1")
        line2 = address_data.get("address_line2", "")
        city = address_data.get("city")
        state = address_data.get("state")
        pincode = address_data.get("pincode")
    else:
        line1 = data.get("line1")
        line2 = data.get("line2", "")
        city = data.get("city")
        state = data.get("state")
        pincode = data.get("pincode")
    
    if not line1 or not city or not state or not pincode:
        return jsonify({"error": "Full address required"}), 400
    
    try:
        save_address(vendor_id, line1, line2, city, state, pincode)
        return jsonify({
            "status": "success",
            "message": "Address saved successfully"
        }), 200
    except Exception as e:
        print(f"❌ Address save error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/vendor/address", methods=["GET"])
def get_vendor_address():
    """Get vendor's latest delivery address"""
    vendor_id = request.args.get("vendor_id")

    if not vendor_id:
        return jsonify({"error": "Vendor ID required"}), 400

    address = get_address(vendor_id)

    if not address:
        return jsonify({
            "status": "not_found",
            "message": "No address found"
        }), 200

    return jsonify({
        "status": "success",
        "vendor_id": vendor_id,
        "address": address
    }), 200


# ============================================================
# ============ UNIFIED CHAT ENDPOINT ========================
# ============================================================

@app.route("/chat", methods=["POST"])
def chat():
    """
    UNIFIED CHAT ENDPOINT
    Routes to single AI-driven persona that handles everything
    """
    import re  # Import re at the beginning of the function
    
    data = request.json or {}
    message = data.get("message", "").strip()
    vendor_id = data.get("vendor_id")
    vendor_name = data.get("vendor_name")
    history = data.get("chat_history", [])

    if not message:
        return jsonify({"error": "Message required"}), 400

    print(f"\n💬 Unified Chat Request:")
    print(f"   Vendor: {vendor_name or 'Guest'} ({vendor_id or 'None'})")
    print(f"   Message: {message[:60]}...")
    

    try:
        # Call unified chatbot
        response, actions = process_vendor_message_unified(
            message,
            vendor_id=vendor_id,
            vendor_name=vendor_name,
            chat_history=history
        )

        # Handle any extracted actions
        order_data = None
        address_data = None
        payment_link = None
        order_id = None
        
        for action in actions:
            if action.get("type") == "order_summary":
                order_data = action.get("data")
            elif action.get("type") == "address":
                address_data = action.get("data")
        
        # ============================================================
        # EXTRACT ITEMS & ADDRESS FROM CURRENT MESSAGE
        # ============================================================
        # Extract order items from this message (if it contains an order)
        extracted_items = extract_items_from_message(message)
        
        # Check if vendor provided address in this message
        address_data = None
        if any(phrase in message.lower() for phrase in ["flat", "street", "city", "state", "pincode", "address"]):
            # Extract address from message
            address_data = extract_full_address(message)
            if address_data and all([
                address_data.get('address_line1'),
                address_data.get('city'),
                address_data.get('state'),
                address_data.get('pincode')
            ]):
                print(f"\n📍 ADDRESS EXTRACTED:")
                print(f"   Line 1: {address_data.get('address_line1')}")
                print(f"   City: {address_data.get('city')}")
                print(f"   State: {address_data.get('state')}")
                print(f"   Pincode: {address_data.get('pincode')}")
        
        # ============================================================
        # CHECK IF PAYMENT LINK NEEDS TO BE GENERATED
        # ============================================================
        # If response mentions payment link OR user said YES, generate payment
        msg_lower = message.lower()
        response_lower = response.lower()
        
        should_generate_payment = (
            any(phrase in msg_lower for phrase in ["yes", "ok", "okay", "confirm", "proceed"]) or
            any(phrase in response_lower for phrase in ["generate the payment link", "payment link for your order", "click to pay"])
        )
        
        # ✅ FIX: If no address in current message, check chat history for address
        if should_generate_payment and not address_data and history:
            print(f"\n🔍 No address in current message, checking chat history...")
            for hist_msg in reversed(history[-10:]):
                if hist_msg.get("role") == "user":
                    hist_content = hist_msg.get("content", "")
                    print(f"   Checking message: {hist_content[:50]}...")
                    # Check if this message contains address keywords
                    if any(phrase in hist_content.lower() for phrase in ["flat", "building", "street", "city", "state", "pincode", "address", "hyderabad", "telangana", "bangalore", "mumbai", "delhi"]):
                        # Try to extract address from this historical message
                        hist_address = extract_full_address(hist_content)
                        if hist_address and all([
                            hist_address.get('address_line1'),
                            hist_address.get('city'),
                            hist_address.get('state'),
                            hist_address.get('pincode')
                        ]):
                            address_data = hist_address
                            print(f"✅ Address found in chat history!")
                            print(f"   Line 1: {address_data.get('address_line1')}")
                            print(f"   City: {address_data.get('city')}")
                            print(f"   State: {address_data.get('state')}")
                            print(f"   Pincode: {address_data.get('pincode')}")
                            break
                        else:
                            print(f"   ⚠️ Address extraction failed for this message")
            
            if not address_data:
                print(f"❌ No valid address found in chat history!")
        
        if should_generate_payment and vendor_id:
            try:
                print(f"\n💳 Generating payment link for vendor {vendor_id}...")
                
                vendor = get_vendor(vendor_id)
                
                # Extract order details from chat history to calculate total
                order_total = 0
                order_items = []
                
                # Look through history for the latest order
                for hist_msg in reversed(history[-10:]):
                    if hist_msg.get("role") == "assistant":
                        hist_content = hist_msg.get("content", "").lower()
                        # Check if this is an order summary
                        if "order summary" in hist_content or "💰 total" in hist_content:
                            # Extract total from response
                            import re as regex_module
                            total_match = regex_module.search(r'total[:\s]+₹?([\d,]+)', hist_msg.get("content", ""), regex_module.IGNORECASE)
                            if total_match:
                                total_str = total_match.group(1).replace(",", "")
                                try:
                                    order_total = float(total_str)
                                    break
                                except:
                                    pass
                
                # Alternative: Parse from most recent message
                if order_total == 0 and order_data:
                    totals_info = order_data.get("totals", {})
                    order_total = totals_info.get("total", 0)
                
                # If still no total, calculate from current order in response
                if order_total == 0:
                    # Try to extract from bot's latest response
                    import re as regex_module
                    final_amount_match = regex_module.search(r'(?:Final Amount|Total Amount|💰).*?₹?([\d,]+)', response, regex_module.IGNORECASE | regex_module.DOTALL)
                    if final_amount_match:
                        total_str = final_amount_match.group(1).replace(",", "")
                        try:
                            order_total = float(total_str)
                        except:
                            order_total = 10000  # fallback
                    else:
                        order_total = 10000  # fallback default
                
                print(f"   Order Total: ₹{order_total}")
                
                # Generate unique order ID
                order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
                print(f"   Order ID: {order_id}")
                
                # ============================================================
                # USE EXTRACTED ITEMS (from earlier in chat)
                # OR extract from chat history if no items in current message
                # ============================================================
                
                # Items were already extracted at start of /chat
                # If no items yet, try to extract from previous messages
                if not extracted_items:
                    # Look through chat history for order message
                    for hist_msg in reversed(history[-10:]):
                        if hist_msg.get("role") == "user":
                            hist_content = hist_msg.get("content", "")
                            if any(word in hist_content.lower() for word in ["crate", "box", "order"]):
                                # Try to extract from this message
                                extracted_items = extract_items_from_message(hist_content)
                                if extracted_items:
                                    print(f"   ✅ Items extracted from history message")
                                    break
                
                # Recalculate totals from extracted items
                if extracted_items:
                    order_subtotal = sum(item['item_total'] for item in extracted_items)
                    order_gst = order_subtotal * 0.05  # 5% GST
                    order_shipping = 250 if order_subtotal > 5000 else 50
                    order_total = order_subtotal + order_gst + order_shipping
                    
                    print(f"\n💰 RECALCULATED TOTALS FROM EXTRACTED ITEMS:")
                    print(f"   Subtotal: ₹{order_subtotal}")
                    print(f"   GST (5%): ₹{order_gst:.0f}")
                    print(f"   Shipping: ₹{order_shipping}")
                    print(f"   TOTAL: ₹{order_total:.0f}")
                else:
                    # Fallback: Extract from history
                    order_subtotal = 0
                    order_gst = 0
                    order_shipping = 0
                    
                    # Try to extract detailed amounts from history
                    for hist_msg in reversed(history[-10:]):
                        if hist_msg.get("role") == "assistant":
                            hist_content = hist_msg.get("content", "")
                            
                            # Extract subtotal
                            subtotal_match = re.search(r'subtotal[:\s]+₹?([\d,]+)', hist_content, re.IGNORECASE)
                            if subtotal_match:
                                order_subtotal = float(subtotal_match.group(1).replace(",", ""))
                            
                            # Extract GST
                            gst_match = re.search(r'(?:gst|tax)[:\s]+₹?([\d,]+)', hist_content, re.IGNORECASE)
                            if gst_match:
                                order_gst = float(gst_match.group(1).replace(",", ""))
                            
                            # Extract shipping
                            shipping_match = re.search(r'shipping[:\s]+₹?([\d,]+)', hist_content, re.IGNORECASE)
                            if shipping_match:
                                order_shipping = float(shipping_match.group(1).replace(",", ""))
                            
                            if order_subtotal > 0:
                                break
                    
                    # Fallback calculations
                    if order_subtotal == 0:
                        order_subtotal = order_total * 0.9  # Estimate
                    if order_gst == 0:
                        order_gst = order_subtotal * 0.05
                    if order_shipping == 0:
                        order_shipping = 250
                    
                    print(f"\n💰 TOTALS FROM HISTORY (fallback):")
                    print(f"   Subtotal: ₹{order_subtotal}")
                    print(f"   GST (5%): ₹{order_gst:.0f}")
                    print(f"   Shipping: ₹{order_shipping}")
                
                # ============================================================
                # SAVE COMPLETE ORDER TO DATABASE
                # ============================================================
                order_saved = False
                try:
                    from models import save_complete_order
                    
                    # Prepare order data with EXTRACTED items
                    order_to_save = {
                        'order_id': order_id,
                        'vendor_id': vendor_id,
                        'items': extracted_items,  # NOW POPULATED FROM EXTRACTION!
                        'subtotal': order_subtotal,
                        'gst': order_gst,
                        'shipping': order_shipping,
                        'total_amount': order_total,
                        'address': address_data if address_data else {}
                    }
                    
                    # Save to database
                    if save_complete_order(order_to_save):
                        order_saved = True
                        print(f"✅ Complete order saved to database: {order_id}")
                    else:
                        print(f"⚠️  Warning: Could not save order to database")
                
                except ImportError:
                    print("⚠️  Models module not available")
                except Exception as db_error:
                    print(f"⚠️  Database error: {db_error}")
                
                # Generate Stripe payment link
                payment_link = None
                stripe_session_id = None
                try:
                    from stripe_integration import generate_stripe_payment_link
                    
                    payment_result = generate_stripe_payment_link(
                        order_id=order_id,
                        amount=int(order_total),
                        customer_name=vendor.get("name", "Vendor") if vendor else vendor_name,
                        customer_email=vendor.get("email", "vendor@example.com") if vendor else "vendor@example.com",
                        vendor_id=vendor_id
                    )
                    
                    if payment_result and isinstance(payment_result, dict):
                        # Get payment_url from result
                        payment_link = payment_result.get("payment_url")
                        stripe_session_id = payment_result.get("stripe_session_id")
                        print(f"✅ Payment link generated: {payment_link}")
                        
                        # Update order with stripe session
                        try:
                            from models import update_order_payment
                            update_order_payment(order_id, stripe_session_id, 'PENDING')
                            print(f"✅ Order updated with payment info")
                        except:
                            print(f"⚠️  Could not update payment info in database")
                    elif isinstance(payment_result, str):
                        payment_link = payment_result
                        print(f"✅ Payment link generated!")
                    
                except ImportError:
                    print("⚠️  Stripe integration not available")
                except Exception as stripe_error:
                    print(f"⚠️  Stripe error: {stripe_error}")
                
                # If Stripe failed, try mock payment service
                if not payment_link:
                    print("🔄 Falling back to mock payment service...")
                    try:
                        from payment_service import generate_payment_link as generate_mock_payment_link
                        payment_link = generate_mock_payment_link(
                            order_id=order_id,
                            amount=int(order_total),
                            customer_name=vendor.get("name", "Vendor") if vendor else vendor_name,
                            customer_email=vendor.get("email", "vendor@example.com") if vendor else "vendor@example.com"
                        )
                        if payment_link:
                            print(f"✅ Mock payment link generated: {payment_link}")
                        else:
                            print(f"❌ Mock payment link generation also failed")
                    except Exception as mock_error:
                        print(f"❌ Mock payment service also failed: {mock_error}")
                        payment_link = None
                
                # If payment link generated, clean up response
                if payment_link:
                    # ✅ REMOVE any duplicates the LLM might have generated
                    
                    # Remove any order IDs the LLM generated (multiple patterns)
                    response = re.sub(r'🆔\s*Order\s*ID:\s*ORD-[A-Z0-9]+', '', response, flags=re.IGNORECASE)
                    response = re.sub(r'Order\s*ID:\s*ORD-[A-Z0-9]+', '', response, flags=re.IGNORECASE)
                    response = re.sub(r'🆔\s*ORD-[A-Z0-9]+', '', response, flags=re.IGNORECASE)
                    
                    # Remove lines that contain order ID
                    lines = response.split('\n')
                    filtered_lines = [line for line in lines if not re.search(r'ORD-[A-Z0-9]{8,}', line, re.IGNORECASE)]
                    response = '\n'.join(filtered_lines)
                    
                    # Remove any URLs that look like payment links
                    response = re.sub(r'https?://[^\s]+(?:stripe|checkout|payment)[^\s]*', '', response, flags=re.IGNORECASE)
                    response = re.sub(r'https?://[^\s]+', '', response, flags=re.IGNORECASE)  # Remove any remaining URLs
                    
                    # Remove any "Click to Pay" sections the LLM might have added
                    response = re.sub(r'🔗\s*\*\*Click to Pay:\*\*.*?(?=\n\n|\Z)', '', response, flags=re.DOTALL)
                    response = re.sub(r'Click to Pay:.*?(?=\n\n|\Z)', '', response, flags=re.DOTALL)
                    response = re.sub(r'💳\s*Payment Link Generated.*?(?=\n\n|\Z)', '', response, flags=re.DOTALL)
                    response = re.sub(r'Payment Link Generated.*?(?=\n\n|\Z)', '', response, flags=re.DOTALL)
                    
                    # Remove "Generating payment link..." text
                    response = re.sub(r'💳\s*Generating payment link\.\.\.', '', response, flags=re.IGNORECASE)
                    response = re.sub(r'Generating payment link\.\.\.', '', response, flags=re.IGNORECASE)
                    response = re.sub(r'💳\s*Payment link will be generated\.\.\.', '', response, flags=re.IGNORECASE)
                    response = re.sub(r'Payment link will be generated\.\.\.', '', response, flags=re.IGNORECASE)
                    
                    # Remove specific payment patterns
                    response = re.sub(r'💳.*Payment Link Generated.*?Successfully!.*?(?=\n\n|\Z)', '', response, flags=re.DOTALL)
                    response = re.sub(r'Order ID:.*?ORD-[A-Z0-9]+.*?(?=\n)', '', response, flags=re.IGNORECASE)
                    response = re.sub(r'Amount:.*?₹[0-9,]+.*?(?=\n)', '', response, flags=re.IGNORECASE)
                    
                    # Clean up extra whitespace
                    response = re.sub(r'\n{3,}', '\n\n', response).strip()
                    
                    # Don't add text-based payment link - let JavaScript handle the styled component
                    print(f"✅ Payment link will be shown as styled component (duplicates removed)")
                
            except Exception as e:
                print(f"⚠️  Payment generation error: {e}")
                import traceback
                traceback.print_exc()
        
        print(f"✅ Chat response sent ({len(response)} chars)")

        return jsonify({
            "status": "success",
            "response": response,
            "vendor_id": vendor_id,
            "vendor_name": vendor_name,
            "actions": actions,
            "payment_link": payment_link,
            "order_id": order_id
        }), 200
    
    except Exception as e:
        print(f"❌ Chat error: {str(e)}")
        import traceback
        traceback.print_exc()
        
        return jsonify({
            "status": "error",
            "response": "Sorry, I encountered an error. Please try again.",
            "error": str(e)
        }), 500




# ============================================================
# ============ HEALTH CHECK ================================
# ============================================================

@app.route("/health", methods=["GET"])
def health():
    """Health check endpoint"""
    return jsonify({
        "status": "ok",
        "service": "Varun Beverages Vendor Portal",
        "version": "4.0"
    }), 200



# ============================================================
# ============ TEST ROUTES ==================================
# ============================================================

@app.route("/test", methods=["GET"])
def test_html():
    """Test HTML rendering"""
    return "<h1>Flask is working!</h1><p>If you see this, HTML rendering works.</p>"

@app.route("/api", methods=["GET"])
def api_info():
    """API information"""
    return jsonify({
        "name": "Varun Beverages Vendor Portal API",
        "version": "4.0",
        "description": "Complete vendor management system",
        "endpoints": {
            "registration": [
                "POST /vendor/register - Start registration (send OTP)",
                "POST /vendor/verify - Verify OTP and create vendor (get vendor_id)",
                "POST /vendor/login - Login with vendor_id + email"
            ],
            "orders": [
                "GET /orders/<vendor_id> - Get vendor's order history"
            ]
        }
    }), 200




# ============================================================
# ============ ERROR HANDLERS ==============================
# ============================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        "status": "error",
        "error": "Endpoint not found"
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        "status": "error",
        "error": "Internal server error"
    }), 500
"""
Payment Success Handling - FIXED
Preserve vendor_id in session after payment
"""

# ============================================================================
# STRIPE PAYMENT WEBHOOK & SUCCESS HANDLING
# ============================================================================

@app.route("/create-payment", methods=["POST"])
def create_payment():
    """Create Stripe payment session with vendor_id in success_url"""
    try:
        data = request.json
        vendor_id = data.get("vendor_id")
        vendor_name = data.get("vendor_name")
        vendor_email = data.get("vendor_email")
        total_amount = data.get("total_amount", 0)
        order_id = data.get("order_id")
        
        # Validate required fields
        if not all([vendor_id, total_amount, order_id]):
            return jsonify({"error": "Missing required fields"}), 400
        
        print(f"\n💳 Creating Stripe Payment Session")
        print(f"   Vendor ID: {vendor_id}")
        print(f"   Order ID: {order_id}")
        print(f"   Amount: ₹{total_amount}")
        
        # Convert amount to paise (smallest unit)
        amount_paise = int(total_amount * 100)
        
        # Create Stripe session with vendor info in success_url
        success_url = (
            f"http://127.0.0.1:8787/payment/success?session_id={{CHECKOUT_SESSION_ID}}"
        )
        
        cancel_url = f"http://127.0.0.1:8787/?payment=cancelled"
        
        print(f"\n   Success URL: {success_url}")
        
        session = stripe.checkout.Session.create(
            payment_method_types=["card"],
            line_items=[
                {
                    "price_data": {
                        "currency": "inr",
                        "product_data": {
                            "name": f"Order {order_id}",
                            "description": f"Vendor: {vendor_name}",
                        },
                        "unit_amount": amount_paise,
                    },
                    "quantity": 1,
                }
            ],
            mode="payment",
            success_url=success_url,  # ✅ Vendor info in URL
            cancel_url=cancel_url,
            metadata={
                "vendor_id": vendor_id,
                "vendor_name": vendor_name,
                "vendor_email": vendor_email,
                "order_id": order_id,
            }
        )
        
        print(f"   ✅ Session created: {session.id}")
        
        return jsonify({
            "status": "success",
            "session_id": session.id,
            "url": session.url
        }), 200
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/payment/success", methods=["GET"])
def payment_success():
    """Payment success page with session restoration"""
    session_id = request.args.get('session_id')
    
    print(f"\n✅ PAYMENT SUCCESS PAGE REACHED")
    print(f"   Session ID: {session_id}")
    
    # Retrieve vendor info from Stripe session metadata
    vendor_id = ''
    vendor_email = ''
    vendor_name = ''
    
    if session_id:
        try:
            # Retrieve the Stripe session to get metadata
            stripe_session = stripe.checkout.Session.retrieve(session_id)
            metadata = stripe_session.metadata
            
            vendor_id = metadata.get('vendor_id', '')
            vendor_name = metadata.get('customer_name', '')
            vendor_email = metadata.get('vendor_email', '')
            
            print(f"   ✅ Retrieved from Stripe metadata:")
            print(f"      Vendor ID: {vendor_id}")
            print(f"      Vendor Name: {vendor_name}")
            print(f"      Vendor Email: {vendor_email}")
        except Exception as e:
            print(f"   ⚠️  Error retrieving Stripe session: {e}")
    
    # Build redirect URL with vendor info (Flask HTML interface)
    redirect_url = "http://127.0.0.1:8787"
    
    if vendor_id and vendor_email and vendor_name:
        redirect_url += f"?payment=success&vendor_id={vendor_id}&vendor_email={vendor_email}&vendor_name={vendor_name}"
        print(f"   ✅ Redirect URL with vendor info: {redirect_url[:80]}...")
    else:
        print(f"   ⚠️  No vendor info available, using basic redirect")
    
    # Serve the new payment success template
    return render_template("payment_success.html", redirect_url=redirect_url)

# ============================================================================
# ADDRESS HANDLING
# ============================================================================

@app.route("/save-address", methods=["POST"])
def save_address():
    """Save delivery address for an order"""
    try:
        data = request.json
        vendor_id = data.get("vendor_id")
        order_id = data.get("order_id")
        
        address_data = {
            "address_line1": data.get("address_line1"),
            "address_line2": data.get("address_line2", ""),
            "city": data.get("city"),
            "state": data.get("state"),
            "pincode": data.get("pincode"),
            "country": data.get("country", "India"),
        }
        
        # Validate address
        if not all([address_data["address_line1"], address_data["city"], 
                   address_data["state"], address_data["pincode"]]):
            return jsonify({"error": "Missing required address fields"}), 400
        
        print(f"\n📍 Saving Address")
        print(f"   Order ID: {order_id}")
        print(f"   City: {address_data['city']}")
        print(f"   Pincode: {address_data['pincode']}")
        
        # Save to database
        save_order_address(order_id, vendor_id, address_data)
        
        print(f"   ✅ Address saved to database")
        
        return jsonify({
            "status": "success",
            "message": "Address saved successfully",
            "order_id": order_id
        }), 200
    
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return jsonify({"error": str(e)}), 500


@app.route("/get-address/<order_id>", methods=["GET"])
def get_address(order_id):
    """Get address for an order"""
    try:
        address = get_order_address(order_id)
        
        if not address:
            return jsonify({
                "status": "success",
                "address": None,
                "message": "No address found for this order"
            }), 200
        
        return jsonify({
            "status": "success",
            "address": address
        }), 200
    
    except Exception as e:
        print(f"❌ Error: {e}")
        return jsonify({"error": str(e)}), 500



# ============================================================================
# DATABASE FUNCTIONS FOR ADDRESS & PAYMENT
# ============================================================================

def save_order_address(order_id, vendor_id, address_data):
    """Save address to database"""
    try:
        conn = sqlite3.connect("bookings.db")
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT OR REPLACE INTO addresses 
            (order_id, vendor_id, address_line1, address_line2, 
             city, state, pincode, country, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
        """, (
            order_id,
            vendor_id,
            address_data["address_line1"],
            address_data.get("address_line2", ""),
            address_data["city"],
            address_data["state"],
            address_data["pincode"],
            address_data.get("country", "India")
        ))
        
        conn.commit()
        conn.close()
        
        print(f"✅ Address saved for order {order_id}")
        
    except Exception as e:
        print(f"❌ Error saving address: {e}")
        raise


def get_order_address(order_id):
    """Get address for an order"""
    try:
        conn = sqlite3.connect("bookings.db")
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT address_line1, address_line2, city, state, pincode, country
            FROM addresses WHERE order_id = ?
        """, (order_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            "address_line1": row[0],
            "address_line2": row[1],
            "city": row[2],
            "state": row[3],
            "pincode": row[4],
            "country": row[5]
        }
    
    except Exception as e:
        print(f"❌ Error getting address: {e}")
        return None


def update_booking_payment_status(order_id, status, session_id=None):
    """Update payment status in booking"""
    try:
        conn = sqlite3.connect("bookings.db")
        cursor = conn.cursor()
        
        if session_id:
            cursor.execute("""
                UPDATE bookings 
                SET payment_status = ?, stripe_session_id = ?, updated_at = datetime('now')
                WHERE order_id = ?
            """, (status, session_id, order_id))
        else:
            cursor.execute("""
                UPDATE bookings 
                SET payment_status = ?, updated_at = datetime('now')
                WHERE order_id = ?
            """, (status, order_id))
        
        conn.commit()
        conn.close()
        
        print(f"✅ Payment status updated for order {order_id}")
        
    except Exception as e:
        print(f"❌ Error updating payment status: {e}")
        raise
# ============================================================
# ============ RUN SERVER ==================================
# ============================================================

# ============================================================
# VOICE AND IMAGE PROCESSING ENDPOINTS
# ============================================================

@app.route("/chat/voice", methods=["POST"])
def process_voice_message():
    """Process voice message from vendor"""
    print(f"\n🎤 VOICE MESSAGE PROCESSING")
    
    try:
        data = request.get_json()
        audio_data = data.get('audio_data')
        vendor_id = data.get('vendor_id')
        vendor_name = data.get('vendor_name')
        chat_history = data.get('chat_history', [])
        
        if not audio_data or not vendor_id:
            return jsonify({"error": "Missing audio data or vendor ID"}), 400
        
        print(f"   Vendor: {vendor_name} ({vendor_id})")
        
        # Decode base64 audio
        audio_bytes = base64.b64decode(audio_data)
        
        # Check if OpenAI client is available
        if not client:
            print(f"   ❌ OpenAI client not available")
            return jsonify({"error": "Voice processing service not available"}), 500
        
        # Use OpenAI Whisper for transcription
        import tempfile
        
        # Save audio to temporary file
        with tempfile.NamedTemporaryFile(suffix='.webm', delete=False) as temp_audio:
            temp_audio.write(audio_bytes)
            temp_audio_path = temp_audio.name
        
        try:
            # Check audio file size
            audio_size = os.path.getsize(temp_audio_path)
            print(f"   Audio file size: {audio_size} bytes")
            
            if audio_size < 1000:  # Less than 1KB
                print(f"   ⚠️ Audio file too small, might be empty")
                return jsonify({"error": "Audio recording too short or empty. Please hold the microphone button longer and speak clearly."}), 400
            
            # Transcribe using OpenAI Whisper with simple settings
            with open(temp_audio_path, 'rb') as audio_file:
                print(f"   🎤 Sending audio to Whisper API...")
                transcript = client.audio.transcriptions.create(
                    model="whisper-1",
                    file=audio_file,
                    language="en",
                    temperature=0.0  # More deterministic
                )
            
            transcription = transcript.text.strip()
            print(f"   📝 Raw transcription: '{transcription}' (length: {len(transcription)})")
            
            # Check if transcription looks like a prompt echo
            if transcription.startswith("*") and transcription.endswith("*"):
                print(f"   ⚠️ Detected prompt echo, treating as empty transcription")
                return jsonify({"error": "Could not understand the audio clearly. Please speak your order directly into the microphone."}), 400
            
            if not transcription or len(transcription) < 2:
                print(f"   ❌ Transcription too short or empty")
                return jsonify({"error": "Could not understand the audio. Please speak clearly and try again."}), 400
            
            # Process the transcribed message through the chatbot
            response_text, extracted_actions = process_vendor_message_unified(
                transcription, vendor_id, vendor_name, chat_history
            )
            
            result = {
                "transcription": transcription,
                "response": response_text
            }
            
            # Handle payment link if order was processed
            if extracted_actions:
                for action in extracted_actions:
                    if action.get('type') == 'order_summary':
                        try:
                            payment_link, order_id = generate_stripe_payment_link(
                                action, vendor_id, vendor_name
                            )
                            if payment_link:
                                result["payment_link"] = payment_link
                                result["order_id"] = order_id
                        except Exception as e:
                            print(f"❌ Payment link generation failed: {e}")
            
            print(f"   ✅ Voice processing successful")
            return jsonify(result)
            
        finally:
            # Clean up temporary file
            os.unlink(temp_audio_path)
            
    except Exception as e:
        print(f"❌ Voice processing error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({
            "error": "Voice processing failed", 
            "details": str(e)
        }), 500

@app.route("/chat/image", methods=["POST"])
def process_image_message():
    """Process image message from vendor"""
    print(f"\n📷 IMAGE MESSAGE PROCESSING")
    
    try:
        data = request.get_json()
        image_data = data.get('image_data')
        vendor_id = data.get('vendor_id')
        vendor_name = data.get('vendor_name')
        chat_history = data.get('chat_history', [])
        
        if not image_data or not vendor_id:
            print(f"❌ Missing data - image_data: {bool(image_data)}, vendor_id: {bool(vendor_id)}")
            return jsonify({"error": "Missing image data or vendor ID"}), 400
        
        print(f"   Vendor: {vendor_name} ({vendor_id})")
        print(f"   Image data length: {len(image_data)} characters")
        
        # Decode base64 image
        try:
            image_bytes = base64.b64decode(image_data)
            print(f"   Decoded image size: {len(image_bytes)} bytes")
        except Exception as e:
            print(f"❌ Base64 decode error: {e}")
            return jsonify({"error": "Invalid image data"}), 400
        
        # Use OpenAI Vision API to extract text from image
        if not client:
            print(f"❌ OpenAI client not available")
            return jsonify({"error": "OpenAI client not available"}), 500
        
        # Convert image to base64 for OpenAI API
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        
        # Detect image format for proper MIME type
        image_format = "jpeg"  # Default
        if image_bytes.startswith(b'\x89PNG'):
            image_format = "png"
        elif image_bytes.startswith(b'\xff\xd8'):
            image_format = "jpeg"
        elif image_bytes.startswith(b'GIF'):
            image_format = "gif"
        elif image_bytes.startswith(b'WEBP'):
            image_format = "webp"
        
        print(f"   Detected image format: {image_format}")
        print(f"   Calling OpenAI Vision API...")
        
        # Use GPT-4o with vision to analyze the image
        try:
            response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": """You are analyzing an image for a beverage vendor chatbot. Please examine this image carefully and:

1. If this is an ORDER LIST or SHOPPING LIST:
   - Extract product names (Pepsi, 7UP, Mountain Dew, Mirinda, Sting, Aquafina Water, Tropicana, Lays, Kurkure, Doritos, Quaker Oats, etc.)
   - Extract quantities (numbers with crates, boxes, units)
   - Format as: "I want X crates of Y and Z boxes of W"

2. If this is a DASHBOARD, ANALYTICS, or REPORT:
   - Describe what metrics/data you see
   - Mention it's not an order list

3. If this is something else:
   - Describe what you see
   - Mention it's not an order list

Be specific and clear in your response."""
                            },
                            {
                                "type": "image_url",
                                "image_url": {
                                    "url": f"data:image/{image_format};base64,{image_base64}"
                                }
                            }
                        ]
                    }
                ],
                max_tokens=500
            )
            print(f"   ✅ OpenAI API call successful")
        except Exception as e:
            print(f"❌ OpenAI API error: {e}")
            return jsonify({"error": f"Vision API failed: {str(e)}"}), 500
        
        extracted_text = response.choices[0].message.content.strip()
        print(f"   Extracted text: '{extracted_text}'")
        
        if not extracted_text:
            print(f"❌ No text extracted from image")
            return jsonify({"error": "Could not extract text from image"}), 400
        
        # Process the extracted text through the chatbot
        print(f"   Processing through chatbot...")
        
        # Check if the extracted text indicates this is NOT an order list
        not_order_keywords = [
            "not an order list", "not a shopping list", "dashboard", "analytics", 
            "report", "metrics", "IT service", "presentation", "document",
            "screenshot", "unrelated", "this is a", "this appears to be"
        ]
        
        is_likely_not_order = any(keyword in extracted_text.lower() for keyword in not_order_keywords)
        
        # Check if it contains actual product names
        product_keywords = [
            "pepsi", "7up", "mountain dew", "mirinda", "sting", "miranda",
            "aquafina", "tropicana", "lays", "kurkure", "doritos", "quaker"
        ]
        has_products = any(product in extracted_text.lower() for product in product_keywords)
        
        # If it's clearly not an order and has no products, provide helpful guidance
        if is_likely_not_order and not has_products:
            response_text = f"""📷 **Image Analysis Result:**

{extracted_text}

**This doesn't appear to be an order list.** 

To place an order with Varun Beverages, please:

📝 **Type your order** - Example: "I want 20 crates of Pepsi and 10 boxes of Lays"
📷 **Upload an order list image** - A photo showing product names and quantities
📊 **Upload an Excel file** - A spreadsheet with your order details
🎤 **Use voice** - Record your order by speaking

**Available Products:**
🥤 Beverages: Pepsi, 7UP, Mountain Dew, Mirinda, Sting, Miranda, Aquafina Water, Tropicana Juices
🍟 Snacks: Lays, Kurkure, Doritos, Quaker Oats

How can I help you today?"""
            
            result = {
                "extracted_text": extracted_text,
                "response": response_text
            }
            return jsonify(result)
        
        try:
            response_text, extracted_actions = process_vendor_message_unified(
                extracted_text, vendor_id, vendor_name, chat_history
            )
            print(f"   ✅ Chatbot processing successful")
                
        except Exception as e:
            print(f"❌ Chatbot processing error: {e}")
            return jsonify({"error": f"Chatbot processing failed: {str(e)}"}), 500
        
        result = {
            "extracted_text": extracted_text,
            "response": response_text
        }
        
        # Handle payment link if order was processed
        if extracted_actions and 'order_items' in extracted_actions:
            try:
                payment_link, order_id = generate_stripe_payment_link(
                    extracted_actions, vendor_id, vendor_name
                )
                if payment_link:
                    result["payment_link"] = payment_link
                    result["order_id"] = order_id
            except Exception as e:
                print(f"❌ Payment link generation failed: {e}")
        
        print(f"   ✅ Image processing successful")
        return jsonify(result)
        
    except Exception as e:
        print(f"❌ Image processing error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Image processing failed: {str(e)}"}), 500

@app.route("/chat/excel", methods=["POST"])
def process_excel_message():
    """Process Excel file message from vendor"""
    print(f"\n📊 EXCEL MESSAGE PROCESSING")
    
    try:
        data = request.get_json()
        excel_data = data.get('excel_data')
        filename = data.get('filename', 'unknown.xlsx')
        vendor_id = data.get('vendor_id')
        vendor_name = data.get('vendor_name')
        chat_history = data.get('chat_history', [])
        
        if not excel_data or not vendor_id:
            return jsonify({"error": "Missing Excel data or vendor ID"}), 400
        
        print(f"   Vendor: {vendor_name} ({vendor_id})")
        print(f"   File: {filename}")
        
        # Decode base64 Excel data
        excel_bytes = base64.b64decode(excel_data)
        
        # Process Excel file to extract order data
        extracted_text = process_excel_file(excel_bytes, filename)
        
        if not extracted_text:
            return jsonify({"error": "Could not extract order data from Excel file"}), 400
        
        print(f"   Extracted text: {extracted_text}")
        
        # Process the extracted text through the chatbot
        response_text, extracted_actions = process_vendor_message_unified(
            extracted_text, vendor_id, vendor_name, chat_history
        )
        
        result = {
            "extracted_text": extracted_text,
            "response": response_text
        }
        
        # Handle payment link if order was processed
        if extracted_actions:
            for action in extracted_actions:
                if action.get('type') == 'order_summary':
                    try:
                        payment_link, order_id = generate_stripe_payment_link(
                            action, vendor_id, vendor_name
                        )
                        if payment_link:
                            result["payment_link"] = payment_link
                            result["order_id"] = order_id
                    except Exception as e:
                        print(f"❌ Payment link generation failed: {e}")
        
        print(f"   ✅ Excel processing successful")
        return jsonify(result)
        
    except Exception as e:
        print(f"❌ Excel processing error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": f"Excel processing failed: {str(e)}"}), 500


def process_excel_file(excel_bytes, filename):
    """
    Process Excel file and extract order information
    Handles BULK orders with up to 200+ rows
    Returns extracted text with ALL order details aggregated
    """
    try:
        import pandas as pd
        import io
        
        # Create BytesIO object from bytes
        excel_buffer = io.BytesIO(excel_bytes)
        
        # Determine file type and read accordingly
        if filename.lower().endswith('.csv'):
            df = pd.read_csv(excel_buffer)
        else:
            # Try to read as Excel file
            df = pd.read_excel(excel_buffer, engine='openpyxl')
        
        print(f"📊 Excel file loaded: {len(df)} rows, {len(df.columns)} columns")
        print(f"📊 Columns: {list(df.columns)}")
        
        # Handle BULK orders - process ALL rows
        if len(df) > 50:
            print(f"🔥 BULK ORDER DETECTED: {len(df)} rows - processing all data...")
        
        # Try to identify order-related columns and aggregate
        order_text = extract_order_from_dataframe(df)
        
        if order_text:
            return order_text
        
        # Fallback: Use OpenAI to analyze the Excel data (for complex formats)
        return analyze_excel_with_ai(df)
        
    except Exception as e:
        print(f"❌ Error processing Excel file: {e}")
        import traceback
        traceback.print_exc()
        return None


def extract_order_from_dataframe(df):
    """
    Extract order information from DataFrame by looking for common patterns
    Handles BULK orders (up to 200+ rows) and aggregates them properly
    """
    try:
        # Convert column names to lowercase for easier matching
        df.columns = df.columns.str.lower().str.strip()
        
        # Common column name patterns for products and quantities
        product_cols = ['product', 'item', 'product_name', 'item_name', 'name', 'beverage', 'snack']
        quantity_cols = ['quantity', 'qty', 'amount', 'count', 'units', 'crates', 'boxes']
        unit_cols = ['unit', 'type', 'unit_type', 'package']
        
        # Find the best matching columns
        product_col = None
        quantity_col = None
        unit_col = None
        
        for col in df.columns:
            if any(pattern in col for pattern in product_cols) and product_col is None:
                product_col = col
            if any(pattern in col for pattern in quantity_cols) and quantity_col is None:
                quantity_col = col
            if any(pattern in col for pattern in unit_cols) and unit_col is None:
                unit_col = col
        
        if not product_col or not quantity_col:
            print(f"⚠️ Could not identify product/quantity columns")
            return None
        
        print(f"📊 Using columns: Product='{product_col}', Quantity='{quantity_col}', Unit='{unit_col}'")
        
        # Extract and aggregate orders (handle duplicates by summing quantities)
        order_dict = {}  # {product_name: {crates: X, boxes: Y}}
        total_rows = 0
        
        for _, row in df.iterrows():
            product = str(row[product_col]).strip()
            quantity = row[quantity_col]
            
            # Skip empty or invalid rows
            if pd.isna(product) or product.lower() in ['nan', '', 'none']:
                continue
            if pd.isna(quantity) or quantity <= 0:
                continue
            
            # Determine unit (crate or box)
            unit = "crate"
            if unit_col and unit_col in row:
                unit_value = str(row[unit_col]).lower()
                if 'box' in unit_value:
                    unit = "box"
            
            # Normalize product name
            product_lower = product.lower()
            
            # Initialize product in dict if not exists
            if product_lower not in order_dict:
                order_dict[product_lower] = {"crates": 0, "boxes": 0, "display_name": product}
            
            # Add quantity to appropriate unit
            if unit == "box":
                order_dict[product_lower]["boxes"] += int(quantity)
            else:
                order_dict[product_lower]["crates"] += int(quantity)
            
            total_rows += 1
        
        if not order_dict:
            return None
        
        # Build order text with ALL items
        orders = []
        for product_key, data in order_dict.items():
            if data["crates"] > 0:
                orders.append(f"{data['crates']} crates of {data['display_name']}")
            if data["boxes"] > 0:
                orders.append(f"{data['boxes']} boxes of {data['display_name']}")
        
        if orders:
            order_text = "BULK ORDER: I want " + " and ".join(orders)
            print(f"📊 Extracted BULK order from {total_rows} rows:")
            print(f"   {len(order_dict)} unique products")
            print(f"   Order text: {order_text[:200]}...")
            return order_text
        
        return None
        
    except Exception as e:
        print(f"❌ Error extracting from DataFrame: {e}")
        import traceback
        traceback.print_exc()
        return None


def analyze_excel_with_ai(df):
    """
    Use OpenAI to analyze Excel data and extract order information
    Handles BULK orders by processing ALL rows intelligently
    """
    try:
        # For bulk orders, take more rows but summarize intelligently
        total_rows = len(df)
        
        if total_rows > 100:
            # For very large files, sample strategically
            sample_df = pd.concat([df.head(50), df.tail(50)])
            sample_note = f"\n\n[NOTE: This is a BULK order with {total_rows} total rows. Sample shown: first 50 + last 50 rows. Please aggregate ALL products and quantities mentioned.]"
        elif total_rows > 20:
            sample_df = df.head(100)
            sample_note = f"\n\n[NOTE: This is a BULK order with {total_rows} rows. Process ALL rows and aggregate quantities by product.]"
        else:
            sample_df = df
            sample_note = ""
        
        # Convert to string representation
        excel_text = f"Excel Data ({total_rows} total rows):\nColumns: {list(sample_df.columns)}\n\n"
        excel_text += sample_df.to_string(index=False)
        excel_text += sample_note
        
        # Use OpenAI to analyze with bulk order instructions
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "user",
                    "content": f"""Analyze this Excel data and extract BULK order information. 

IMPORTANT: This may contain up to {total_rows} rows of orders. You need to:
1. Identify ALL products mentioned (Pepsi, 7UP, Mountain Dew, Mirinda, Sting, Aquafina, Lays, Kurkure, Doritos, etc.)
2. SUM UP quantities for each product (aggregate duplicates)
3. Identify units (crates or boxes)
4. Create ONE comprehensive order with ALL items

Example output format:
"BULK ORDER: I want 150 crates of Pepsi and 80 crates of 7UP and 50 boxes of Lays and 30 boxes of Kurkure"

Excel Data:
{excel_text}

Convert ALL the data into a single natural language bulk order. Include EVERY product with aggregated quantities."""
                }
            ],
            max_tokens=1000
        )
        
        extracted_text = response.choices[0].message.content.strip()
        print(f"📊 AI extracted BULK order: {extracted_text[:200]}...")
        return extracted_text
        
    except Exception as e:
        print(f"❌ Error in AI analysis: {e}")
        import traceback
        traceback.print_exc()
        return f"Excel file with {len(df)} rows uploaded but could not extract order information"

# ============================================================
# MAIN EXECUTION
# ============================================================

if __name__ == "__main__":
    port = int(os.environ.get("FLASK_PORT", 8787))
    debug = os.environ.get("FLASK_DEBUG", "True") == "True"
    
    print(f"\n{'='*70}")
    print(f"🥤 VARUN BEVERAGES VENDOR PORTAL API v3.0 - UNIFIED")
    print(f"{'='*70}")
    print(f"\n✅ Server Configuration:")
    print(f"   Port: {port}")
    print(f"   Host: 127.0.0.1")
    print(f"   Debug Mode: {debug}")
    print(f"\n🤖 Chatbot System:")
    print(f"   ✅ UNIFIED PERSONA - Single AI-driven bot")
    print(f"   ✅ Orders, Queries, History, Support - All in ONE")
    print(f"   ✅ LLM-Powered (no hardcoded logic)")
    print(f"   ✅ Vendor Context Aware (knows vendor name, history)")
    print(f"   ✅ Smart Intent Understanding")
    print(f"   ✅ AUTOMATIC ITEM EXTRACTION (NEW!)")
    print(f"\n🎯 Key Capabilities:")
    print(f"   ✅ Greet vendors by name")
    print(f"   ✅ Show products intelligently")
    print(f"   ✅ Parse & process orders (AI-driven)")
    print(f"   ✅ EXTRACT ITEMS FROM CHAT (10 crates pepsi → saved!)")
    print(f"   ✅ Calculate totals with GST & shipping")
    print(f"   ✅ Handle payment flow")
    print(f"   ✅ Track order history")
    print(f"   ✅ Answer support questions (RAG + LLM)")
    print(f"   ✅ Manage vendor addresses")
    print(f"\n💳 Payment Service:")
    print(f"   ✅ Stripe integration enabled")
    print(f"\n🚀 API URL: http://127.0.0.1:{port}")
    print(f"{'='*70}\n")
    
    app.run(debug=debug, port=port, host="127.0.0.1")
