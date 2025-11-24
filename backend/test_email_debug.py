import os
from dotenv import load_dotenv
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Load environment variables
load_dotenv()

print("=" * 60)
print("📧 Email Configuration Test")
print("=" * 60)

# Get configuration
SENDER_EMAIL = os.getenv("SENDER_EMAIL")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD")
SMTP_SERVER = os.getenv("SMTP_SERVER")
SMTP_PORT = os.getenv("SMTP_PORT")

print(f"\n1️⃣ Reading Configuration:")
print(f"   SENDER_EMAIL: {SENDER_EMAIL}")
print(f"   SENDER_PASSWORD: {'✅ SET' if SENDER_PASSWORD and SENDER_PASSWORD != 'your-app-password' else '❌ NOT SET'}")
print(f"   SMTP_SERVER: {SMTP_SERVER}")
print(f"   SMTP_PORT: {SMTP_PORT}")

# Check if values are set
if not SENDER_EMAIL or SENDER_EMAIL == "your-email@gmail.com":
    print("\n❌ ERROR: SENDER_EMAIL not configured in .env")
    print("   Fix: Set SENDER_EMAIL=your-actual-email@gmail.com")
    exit(1)

if not SENDER_PASSWORD or SENDER_PASSWORD == "your-app-password":
    print("\n❌ ERROR: SENDER_PASSWORD not configured in .env")
    print("   Fix: Set SENDER_PASSWORD to your 16-character App Password")
    print("   Get from: https://myaccount.google.com/apppasswords")
    exit(1)

print("\n✅ Configuration values are set\n")

# Test SMTP connection
print("2️⃣ Testing SMTP Connection:")
print(f"   Connecting to {SMTP_SERVER}:{SMTP_PORT}...")

try:
    with smtplib.SMTP(SMTP_SERVER, int(SMTP_PORT)) as server:
        print("   ✅ Connected to SMTP server")
        
        print(f"   Starting TLS encryption...")
        server.starttls()
        print("   ✅ TLS encryption started")
        
        print(f"   Logging in as {SENDER_EMAIL}...")
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        print("   ✅ Login successful!")
        
    print("\n✅ SMTP Connection Test PASSED")
    
except smtplib.SMTPAuthenticationError as e:
    print(f"\n❌ Authentication Failed: {e}")
    print("\n   This means your email or password is wrong")
    print("   Check:")
    print("   ✓ SENDER_EMAIL is your Gmail address")
    print("   ✓ SENDER_PASSWORD is the 16-char App Password (NOT account password)")
    print("   ✓ 2-Step Verification is enabled on your Google Account")
    print("   ✓ Get fresh App Password from: https://myaccount.google.com/apppasswords")
    exit(1)
    
except smtplib.SMTPException as e:
    print(f"\n❌ SMTP Error: {e}")
    print("   Check your SMTP settings in .env")
    exit(1)
    
except Exception as e:
    print(f"\n❌ Connection Error: {e}")
    exit(1)

# Test sending email
print("\n3️⃣ Testing Email Send:")

try:
    # Create test email
    msg = MIMEMultipart()
    msg["Subject"] = "🥤 Test Email from Varun Beverages"
    msg["From"] = SENDER_EMAIL
    msg["To"] = SENDER_EMAIL  # Send to yourself
    
    html_content = """
    <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; }
                .container { max-width: 600px; margin: 0 auto; padding: 20px; }
                .header { background: #2196F3; color: white; padding: 20px; border-radius: 8px; text-align: center; }
                .content { background: #f5f5f5; padding: 20px; margin: 20px 0; border-radius: 8px; }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>✅ Test Email</h1>
                </div>
                <div class="content">
                    <p>If you see this, emails are working correctly!</p>
                    <p><strong>Your OTP configuration is correct.</strong></p>
                    <p>You can now register vendors and they will receive OTP emails.</p>
                </div>
            </div>
        </body>
    </html>
    """
    
    msg.attach(MIMEText(html_content, "html"))
    
    # Send email
    print(f"   Sending test email to {SENDER_EMAIL}...")
    
    with smtplib.SMTP(SMTP_SERVER, int(SMTP_PORT)) as server:
        server.starttls()
        server.login(SENDER_EMAIL, SENDER_PASSWORD)
        server.send_message(msg)
    
    print("   ✅ Test email sent!")
    print(f"\n✅ Check your email at {SENDER_EMAIL}")
    print("   You should receive a test email within 30 seconds")
    print("   If not received:")
    print("   - Check your spam/junk folder")
    print("   - Wait a minute and refresh")
    
except Exception as e:
    print(f"\n❌ Error sending email: {e}")
    exit(1)

print("\n" + "=" * 60)
print("✅ All Tests Passed!")
print("=" * 60)
print("\nYour email configuration is working correctly.")
print("\nNext steps:")
print("  1. Restart the backend: python app.py")
print("  2. Try vendor registration in chatbot")
print("  3. You will receive OTP in your email")
print("=" * 60)