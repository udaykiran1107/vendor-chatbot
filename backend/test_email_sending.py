"""
Quick test to check if order_confirmation_email.py works
Run this to verify email setup
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

print("=" * 60)
print("📧 EMAIL CONFIGURATION TEST")
print("=" * 60)

# Check environment variables
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", 587))

print(f"\n✅ ENVIRONMENT VARIABLES:")
print(f"   SENDER_EMAIL: {SENDER_EMAIL}")
print(f"   SENDER_PASSWORD: {'*' * len(SENDER_PASSWORD) if SENDER_PASSWORD else 'NOT SET'}")
print(f"   SMTP_SERVER: {SMTP_SERVER}")
print(f"   SMTP_PORT: {SMTP_PORT}")

if not SENDER_EMAIL or not SENDER_PASSWORD:
    print("\n❌ ERROR: SENDER_EMAIL or SENDER_PASSWORD not set in .env!")
    sys.exit(1)

print("\n✅ Configuration looks good!")

# Test 1: Check if order_confirmation_email.py exists
print("\n" + "=" * 60)
print("TEST 1: Check if order_confirmation_email.py exists")
print("=" * 60)

try:
    from order_confirmation_email import send_order_confirmation_email
    print("✅ order_confirmation_email module imported successfully!")
except ImportError as e:
    print(f"❌ IMPORT ERROR: {e}")
    print("\n   Fix: Make sure order_confirmation_email.py is in the same folder as this script")
    sys.exit(1)

# Test 2: Try sending a test email
print("\n" + "=" * 60)
print("TEST 2: Send a TEST email")
print("=" * 60)

test_email = "vinnyvirat1@gmail.com"  # Change this to your email
test_items = [
    {
        'product_name': 'Sting',
        'quantity': 10,
        'size': '1L',
        'price_per_unit': 480,
        'total': 4800
    }
]

print(f"\nSending test email to: {test_email}")
print(f"Items: {test_items}")
print(f"Total: ₹4800")

result = send_order_confirmation_email(
    vendor_email=test_email,
    vendor_name="Test Vendor",
    vendor_id="VD-TEST",
    order_id="ORD-TEST123",
    order_items=test_items,
    total_amount=4800
)

if result:
    print("\n✅ TEST EMAIL SENT SUCCESSFULLY!")
    print(f"\n📧 Check your email: {test_email}")
    print("   Check: Inbox, Spam, Promotions, Updates folders")
else:
    print("\n❌ TEST EMAIL FAILED!")
    print("   Check .env configuration")
    print("   Make sure SENDER_PASSWORD is an App Password, not regular password")

print("\n" + "=" * 60)