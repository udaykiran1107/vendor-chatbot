import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

# =====================================================
# EMAIL CONFIGURATION
# =====================================================
# Update these with your email credentials
SENDER_EMAIL = os.getenv("SENDER_EMAIL", "your-email@gmail.com")
SENDER_PASSWORD = os.getenv("SENDER_PASSWORD", "your-app-password")
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp.gmail.com")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))

# =====================================================
# SEND OTP EMAIL
# =====================================================
def send_otp_email(recipient_email: str, otp: str, vendor_name: str) -> bool:
    """
    Send OTP email to vendor
    
    Args:
        recipient_email: Email to send OTP to
        otp: OTP code
        vendor_name: Vendor's name
    
    Returns:
        True if sent successfully, False otherwise
    """
    try:
        # Create email message
        subject = "🥤 Varun Beverages - Your OTP Verification Code"
        
        html_content = f"""
        <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: #2196F3; color: white; padding: 20px; border-radius: 8px; text-align: center; }}
                    .content {{ background: #f5f5f5; padding: 20px; margin: 20px 0; border-radius: 8px; }}
                    .otp-box {{ background: #fff; border: 2px solid #2196F3; padding: 20px; margin: 20px 0; text-align: center; border-radius: 8px; }}
                    .otp-code {{ font-size: 36px; font-weight: bold; color: #2196F3; letter-spacing: 5px; }}
                    .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 20px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🥤 Varun Beverages</h1>
                    </div>
                    
                    <div class="content">
                        <p>Hi <strong>{vendor_name}</strong>,</p>
                        
                        <p>Thank you for registering with Varun Beverages! Your OTP verification code is:</p>
                        
                        <div class="otp-box">
                            <div class="otp-code">{otp}</div>
                        </div>
                        
                        <p>This OTP is valid for <strong>10 minutes</strong>. Please do not share this code with anyone.</p>
                        
                        <p>If you didn't request this, please ignore this email.</p>
                        
                        <p style="margin-top: 30px;">Best regards,<br><strong>Varun Beverages Team</strong></p>
                    </div>
                    
                    <div class="footer">
                        <p>© 2024 Varun Beverages. All rights reserved.</p>
                        <p>This is an automated message, please do not reply to this email.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        
        # Create message
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = SENDER_EMAIL
        msg["To"] = recipient_email
        
        # Attach HTML content
        msg.attach(MIMEText(html_content, "html"))
        
        # Send email
        print(f"📧 Sending OTP to {recipient_email}...")
        
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ OTP sent successfully to {recipient_email}")
        return True
    
    except smtplib.SMTPAuthenticationError:
        print(f"❌ Authentication failed. Check your email and password.")
        return False
    except smtplib.SMTPException as e:
        print(f"❌ SMTP error: {e}")
        return False
    except Exception as e:
        print(f"❌ Error sending email: {e}")
        return False


# =====================================================
# SEND WELCOME EMAIL
# =====================================================
def send_welcome_email(recipient_email: str, vendor_id: str, vendor_name: str) -> bool:
    """Send welcome email after successful registration"""
    try:
        subject = "🥤 Welcome to Varun Beverages!"
        
        html_content = f"""
        <html>
            <head>
                <style>
                    body {{ font-family: Arial, sans-serif; }}
                    .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
                    .header {{ background: #4CAF50; color: white; padding: 20px; border-radius: 8px; text-align: center; }}
                    .content {{ background: #f5f5f5; padding: 20px; margin: 20px 0; border-radius: 8px; }}
                    .info-box {{ background: #fff; border-left: 4px solid #4CAF50; padding: 15px; margin: 15px 0; }}
                    .footer {{ text-align: center; color: #666; font-size: 12px; margin-top: 20px; }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>✅ Welcome to Varun Beverages!</h1>
                    </div>
                    
                    <div class="content">
                        <p>Hi <strong>{vendor_name}</strong>,</p>
                        
                        <p>Your account has been successfully created! 🎉</p>
                        
                        <div class="info-box">
                            <p><strong>Your Vendor ID:</strong></p>
                            <p style="font-size: 18px; color: #2196F3; font-weight: bold;">{vendor_id}</p>
                        </div>
                        
                        <p>You can now login with your email and vendor ID to start placing orders.</p>
                        
                        <p><strong>Next Steps:</strong></p>
                        <ul>
                            <li>Login to your account</li>
                            <li>Browse our products</li>
                            <li>Place your first order</li>
                        </ul>
                        
                        <p style="margin-top: 30px;">Best regards,<br><strong>Varun Beverages Team</strong></p>
                    </div>
                    
                    <div class="footer">
                        <p>© 2024 Varun Beverages. All rights reserved.</p>
                    </div>
                </div>
            </body>
        </html>
        """
        
        msg = MIMEMultipart("alternative")
        msg["Subject"] = subject
        msg["From"] = SENDER_EMAIL
        msg["To"] = recipient_email
        
        msg.attach(MIMEText(html_content, "html"))
        
        print(f"📧 Sending welcome email to {recipient_email}...")
        
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
        
        print(f"✅ Welcome email sent to {recipient_email}")
        return True
    
    except Exception as e:
        print(f"❌ Error sending welcome email: {e}")
        return False


# =====================================================
# TEST EMAIL CONFIGURATION
# =====================================================
def test_email_config() -> bool:
    """Test if email configuration is correct"""
    try:
        print("🔍 Testing email configuration...")
        
        if SENDER_EMAIL == "your-email@gmail.com":
            print("❌ SENDER_EMAIL not configured. Set it in .env file")
            return False
        
        if SENDER_PASSWORD == "your-app-password":
            print("❌ SENDER_PASSWORD not configured. Set it in .env file")
            return False
        
        print(f"📧 SENDER_EMAIL: {SENDER_EMAIL}")
        print(f"🔐 SMTP_SERVER: {SMTP_SERVER}:{SMTP_PORT}")
        
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
        
        print("✅ Email configuration is correct!")
        return True
    
    except smtplib.SMTPAuthenticationError:
        print("❌ Authentication failed. Check email and password.")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False


if __name__ == "__main__":
    # Test configuration
    if test_email_config():
        print("\n✅ Ready to send emails!")
    else:
        print("\n❌ Configure email first!")