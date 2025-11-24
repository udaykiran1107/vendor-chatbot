from flask import Flask, request, jsonify
import uuid
import os
from dotenv import load_dotenv
from db_init import init_db
from models import (
    create_vendor, verify_vendor, get_vendor_by_email_and_id,
    get_vendor, save_booking, list_bookings, vendor_exists
)
from email_service import send_otp_email, send_welcome_email
from otp_service import generate_otp, save_otp, verify_otp, clear_otp
from product_utils import extract_product_from_message, get_products_by_category, extract_quantity_from_message
from vendor_chatbot import process_vendor_message
from web_scraper import get_scraper, FALLBACK_PRODUCTS

# ✅ Payment service import (ADDED — not replacing anything)
from cashfree_service import generate_payment_link

load_dotenv()

app = Flask(__name__)
DB_PATH = "bookings.db"
init_db(DB_PATH)

# ============================================================
# ============ AUTHENTICATION ENDPOINTS =======================
# ============================================================

@app.route("/vendor/register", methods=["POST"])
def vendor_register():
    """Send OTP — vendor is NOT created yet"""
    data = request.json or {}
    name = data.get("name", "").strip()
    email = data.get("email", "").strip()

    if not name or not email:
        return jsonify({"error": "Name and email required"}), 400

    # Check if vendor already exists
    existing = vendor_exists(email)
    if existing:
        print(f"⚠️  Email already registered: {email} (Vendor ID: {existing})")
        return jsonify({
            "status": "existing",
            "message": "Email already registered",
            "vendor_id": existing
        }), 200

    # Generate OTP
    print(f"\n📝 New registration request:")
    print(f"   Name: {name}")
    print(f"   Email: {email}")
    
    otp = generate_otp()
    print(f"✅ OTP generated: {otp}")
    
    save_otp(email, otp)
    print(f"✅ OTP saved in storage")
    
    # Send OTP via email
    print(f"📧 Sending OTP to {email}...")
    email_sent = send_otp_email(email, otp, name)
    print(f"   Email send result: {email_sent}")

    if email_sent:
        print(f"✅ OTP sent successfully to {email}\n")
        return jsonify({
            "status": "success",
            "message": "OTP sent to your email",
            "email": email,
            "name": name,
            "otp": otp  # For development/testing only, remove in production
        }), 200
    else:
        print(f"❌ Failed to send OTP to {email}\n")
        return jsonify({
            "status": "error",
            "message": "Failed to send OTP"
        }), 500


@app.route("/vendor/verify", methods=["POST"])
def vendor_verify():
    """Verify OTP and create vendor account"""
    data = request.json or {}
    email = data.get("email", "").strip()
    name = data.get("name", "").strip()
    code = data.get("code", "").strip()

    if not email or not name or not code:
        return jsonify({"error": "Email, name, OTP required"}), 400

    print(f"\n🔐 OTP Verification:")
    print(f"   Email: {email}")
    print(f"   OTP Code: {code}")

    # Verify OTP
    if not verify_otp(email, code):
        print(f"❌ OTP verification failed for {email}")
        return jsonify({"error": "Invalid or expired OTP"}), 400

    print(f"✅ OTP verified successfully")

    # Create vendor
    result = create_vendor(name, email)
    vendor_id = result.get("vendor_id")
    print(f"✅ Vendor created: {vendor_id}")

    # ============================================================
    # Mark vendor as verified (No change — original code kept)
    # ============================================================
    print(f"🔐 Marking vendor as verified...")
    try:
        import sqlite3
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE vendors 
            SET is_verified = 1 
            WHERE vendor_id = ?
        """, (vendor_id,))
        conn.commit()
        conn.close()
        print(f"✅ Vendor {vendor_id} marked as verified (is_verified = 1)")
    except Exception as e:
        print(f"⚠️  Warning: Could not mark vendor as verified: {e}")

    clear_otp(email)

    print(f"📧 Sending welcome email to {email}...")
    send_welcome_email(email, vendor_id, name)
    print(f"✅ Welcome email sent\n")

    return jsonify({
        "status": "success",
        "message": "Vendor created successfully",
        "vendor_id": vendor_id,
        "name": name
    }), 200


@app.route("/vendor/login", methods=["POST"])
def vendor_login():
    data = request.json or {}
    email = data.get("email", "").strip()
    vendor_id = data.get("vendor_id", "").strip()

    if not email or not vendor_id:
        return jsonify({"error": "Email and vendor ID required"}), 400

    print(f"\n🔑 Login attempt:")
    print(f"   Email: {email}")
    print(f"   Vendor ID: {vendor_id}")

    vendor = get_vendor_by_email_and_id(email, vendor_id)
    if vendor:
        print(f"✅ Login successful for {vendor_id}\n")
        return jsonify({
            "status": "success",
            "vendor_id": vendor["vendor_id"],
            "name": vendor["name"],
            "email": vendor["email"]
        }), 200

    print(f"❌ Login failed - invalid credentials\n")
    return jsonify({"error": "Invalid login credentials"}), 401


# ============================================================
# ============ PAYMENT WEBHOOK (ADDED) ========================
# ============================================================

@app.route("/payment/webhook", methods=["POST"])
def payment_webhook():
    data = request.json
    print("Cashfree Webhook Data:", data)

    order_id = data.get("data", {}).get("order", {}).get("order_id")
    status = data.get("data", {}).get("order", {}).get("order_status")

    if status == "PAID":
        print(f"Payment Successful for Order: {order_id}")
        return {"status": "success"}, 200

    return {"status": "ignored"}, 200


# ============================================================
# ============ PRODUCT ENDPOINTS ==============================
# ============================================================

@app.route("/products", methods=["GET"])
def get_all_products():
    category = request.args.get("category")

    if category:
        return jsonify({
            "category": category,
            "products": get_products_by_category(category)
        })

    return jsonify(get_products_by_category())


@app.route("/scrape/products", methods=["GET"])
def scrape_products():
    try:
        scraper = get_scraper()
        products = scraper.get_all_products()

        if not products:
            return jsonify({
                "status": "warning",
                "message": "Using fallback products",
                "products": FALLBACK_PRODUCTS
            })

        return jsonify({
            "status": "success",
            "products": products
        })

    except Exception as e:
        return jsonify({
            "status": "error",
            "message": str(e),
            "products": FALLBACK_PRODUCTS
        })


# ============================================================
# ============ ORDER ENDPOINTS ================================
# ============================================================

@app.route("/book", methods=["POST"])
def book_item():
    data = request.json or {}
    vendor_id = data.get("vendor_id")
    product = data.get("product")
    qty = data.get("qty", 1)

    if not vendor_id or not product:
        return jsonify({"error": "Vendor ID and product required"}), 400

    vendor = get_vendor(vendor_id)
    if not vendor:
        return jsonify({"error": "Vendor not found"}), 404

    if not vendor.get("is_verified"):
        return jsonify({"error": "Vendor not verified"}), 403

    save_booking(vendor_id, product.get("name"), product.get("url", ""), int(qty))

    return jsonify({"message": "Order confirmed"}), 200


@app.route("/bookings/<vendor_id>", methods=["GET"])
def get_vendor_bookings(vendor_id):
    if not vendor_id:
        return jsonify({"error": "Vendor ID required"}), 400

    return jsonify({"bookings": list_bookings(vendor_id)})


# ============================================================
# ============ CHAT ENDPOINT =================================
# ============================================================

@app.route("/chat", methods=["POST"])
def chat():
    data = request.json or {}
    message = data.get("message", "").strip()
    vendor_id = data.get("vendor_id")
    history = data.get("chat_history", [])

    if not message:
        return jsonify({"error": "Message required"}), 400

    try:
        response, _ = process_vendor_message(message, vendor_id=vendor_id, chat_history=history)

        return jsonify({
            "response": response,
            "vendor_id": vendor_id
        })
    except Exception as e:
        return jsonify({"error": f"Chat error: {str(e)}"}), 500


# ============================================================
# ============ HEALTH CHECK ==================================
# ============================================================

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


# ============================================================
# ============ ROOT ==========================================
# ============================================================

@app.route("/", methods=["GET"])
def index():
    return jsonify({
        "name": "Varun Beverages Vendor Portal API",
        "version": "2.0",
        "description": "Backend API for vendor registration, OTP verification, and ordering",
        "endpoints": {
            "authentication": [
                "/vendor/register (POST)",
                "/vendor/verify (POST)",
                "/vendor/login (POST)"
            ],
            "products": [
                "/products (GET)",
                "/scrape/products (GET)"
            ],
            "orders": [
                "/book (POST)",
                "/bookings/<vendor_id> (GET)"
            ],
            "chat": [
                "/chat (POST)"
            ],
            "health": [
                "/health (GET)"
            ]
        }
    })


# ============================================================
# ============ ERROR HANDLERS ================================
# ============================================================

@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500


# ============================================================

if __name__ == "__main__":
    port = int(os.environ.get("FLASK_PORT", 8787))
    debug = os.environ.get("FLASK_DEBUG", "True") == "True"
    print(f"🚀 API running on port {port}")
    print(f"📧 Email OTP enabled (check .env configuration)")
    app.run(debug=debug, port=port)
