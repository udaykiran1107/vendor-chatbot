"""
Email Service - Send OTP and welcome emails with vendor_id
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from dotenv import load_dotenv

load_dotenv()

# Email configuration
EMAIL_ADDRESS = os.getenv("EMAIL_ADDRESS", "your_email@gmail.com")
EMAIL_PASSWORD = os.getenv("EMAIL_PASSWORD", "your_app_password")
SMTP_SERVER = "smtp.gmail.com"
SMTP_PORT = 587

def send_email(recipient_email, subject, html_body):
    """
    Send email using Gmail SMTP
    
    Args:
        recipient_email: Email to send to
        subject: Email subject
        html_body: HTML email body
    
    Returns:
        True if sent, False otherwise
    """
    try:
        print(f"\n📧 Sending Email:")
        print(f"   To: {recipient_email}")
        print(f"   Subject: {subject}")
        
        # Create message
        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = EMAIL_ADDRESS
        message["To"] = recipient_email
        
        # Attach HTML body
        message.attach(MIMEText(html_body, "html"))
        
        # Send via Gmail SMTP
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.sendmail(EMAIL_ADDRESS, recipient_email, message.as_string())
        
        print(f"   ✅ Email sent successfully!")
        return True
    
    except Exception as e:
        print(f"   ❌ Error sending email: {e}")
        return False


def send_otp_email(email, otp, name):
    """
    Send OTP for registration
    
    Args:
        email: Recipient email
        otp: OTP code
        name: Vendor name
    
    Returns:
        True if sent, False otherwise
    """
    
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                
                <h2 style="color: #333; text-align: center;">🥤 Varun Beverages</h2>
                <h3 style="color: #666; text-align: center;">Vendor Portal</h3>
                
                <hr style="border: none; border-top: 2px solid #e0e0e0; margin: 20px 0;">
                
                <p style="font-size: 16px; color: #333;">Hi <strong>{name}</strong>,</p>
                
                <p style="font-size: 14px; color: #666; line-height: 1.6;">
                    Welcome to Varun Beverages! We're excited to have you as our vendor partner.
                </p>
                
                <p style="font-size: 14px; color: #666; line-height: 1.6;">
                    Your One-Time Password (OTP) for registration is:
                </p>
                
                <div style="background-color: #f0f0f0; padding: 20px; border-radius: 5px; text-align: center; margin: 20px 0;">
                    <span style="font-size: 36px; font-weight: bold; color: #2196F3; letter-spacing: 3px;">{otp}</span>
                </div>
                
                <p style="font-size: 14px; color: #666; line-height: 1.6;">
                    This OTP will expire in <strong>10 minutes</strong>.
                </p>
                
                <p style="font-size: 14px; color: #666; line-height: 1.6;">
                    If you didn't request this OTP, please ignore this email.
                </p>
                
                <hr style="border: none; border-top: 2px solid #e0e0e0; margin: 20px 0;">
                
                <p style="font-size: 12px; color: #999; text-align: center;">
                    © 2025 Varun Beverages. All rights reserved.
                </p>
            </div>
        </body>
    </html>
    """
    
    return send_email(email, "🔐 Varun Beverages - Your OTP Code", html_body)


def send_welcome_email(email, vendor_id, name):
    """
    Send welcome email with vendor_id after registration
    
    Args:
        email: Recipient email
        vendor_id: Generated vendor ID (VND-abc123)
        name: Vendor name
    
    Returns:
        True if sent, False otherwise
    """
    
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                
                <h2 style="color: #333; text-align: center;">🥤 Varun Beverages</h2>
                <h3 style="color: #4CAF50; text-align: center;">Welcome Aboard!</h3>
                
                <hr style="border: none; border-top: 2px solid #e0e0e0; margin: 20px 0;">
                
                <p style="font-size: 16px; color: #333;">Hi <strong>{name}</strong>,</p>
                
                <p style="font-size: 14px; color: #666; line-height: 1.6;">
                    🎉 Your account has been created successfully! You are now registered as a vendor with Varun Beverages.
                </p>
                
                <div style="background-color: #e8f5e9; padding: 20px; border-radius: 5px; margin: 20px 0; border-left: 4px solid #4CAF50;">
                    <p style="font-size: 14px; color: #333; margin: 0 0 10px 0;">
                        <strong>✅ Account Created Successfully</strong>
                    </p>
                    <p style="font-size: 12px; color: #666; margin: 0;">
                        Your vendor account is now active and ready to use!
                    </p>
                </div>
                
                <h3 style="color: #333; margin-top: 25px;">📝 Login Credentials</h3>
                
                <div style="background-color: #f0f0f0; padding: 20px; border-radius: 5px; margin: 15px 0;">
                    <p style="font-size: 13px; color: #666; margin: 0 0 10px 0;">
                        <strong>Email:</strong><br>
                        <code style="background-color: #e0e0e0; padding: 5px 10px; border-radius: 3px; font-family: monospace;">{email}</code>
                    </p>
                    <p style="font-size: 13px; color: #666; margin: 0;">
                        <strong>Vendor ID:</strong><br>
                        <code style="background-color: #e0e0e0; padding: 5px 10px; border-radius: 3px; font-family: monospace; font-size: 14px; font-weight: bold;">{vendor_id}</code>
                    </p>
                </div>
                
                <h3 style="color: #333; margin-top: 25px;">🔐 How to Login</h3>
                
                <ol style="font-size: 14px; color: #666; line-height: 1.8;">
                    <li>Go to Varun Beverages Vendor Portal</li>
                    <li>Enter your Email: <code style="background-color: #f0f0f0; padding: 2px 5px;">{email}</code></li>
                    <li>Enter your Vendor ID: <code style="background-color: #f0f0f0; padding: 2px 5px;">{vendor_id}</code></li>
                    <li>Click Login and you're ready to start ordering!</li>
                </ol>
                
                <h3 style="color: #333; margin-top: 25px;">📦 What You Can Do</h3>
                
                <ul style="font-size: 14px; color: #666; line-height: 1.8;">
                    <li>✅ Browse and order products</li>
                    <li>✅ Track your order history</li>
                    <li>✅ Check delivery status</li>
                    <li>✅ Manage your addresses</li>
                    <li>✅ Ask questions about orders</li>
                </ul>
                
                <div style="background-color: #fff3cd; padding: 15px; border-radius: 5px; margin: 25px 0; border-left: 4px solid #ffc107;">
                    <p style="font-size: 13px; color: #333; margin: 0;">
                        <strong>💡 Tip:</strong> Save your Vendor ID in a safe place. You'll need it every time you login!
                    </p>
                </div>
                
                <p style="font-size: 14px; color: #666; line-height: 1.6; margin-top: 25px;">
                    If you have any questions or need assistance, please don't hesitate to contact our support team.
                </p>
                
                <p style="font-size: 14px; color: #666;">
                    Happy ordering! 🚀
                </p>
                
                <hr style="border: none; border-top: 2px solid #e0e0e0; margin: 20px 0;">
                
                <p style="font-size: 12px; color: #999; text-align: center;">
                    © 2025 Varun Beverages. All rights reserved.<br>
                    <a href="#" style="color: #2196F3; text-decoration: none;">Contact Support</a> | 
                    <a href="#" style="color: #2196F3; text-decoration: none;">FAQ</a>
                </p>
            </div>
        </body>
    </html>
    """
    
    return send_email(email, f"✅ Welcome to Varun Beverages - Your Vendor ID: {vendor_id}", html_body)


def send_order_confirmation_email(email, name, order_id, items, total_amount):
    """
    Send order confirmation email
    
    Args:
        email: Recipient email
        name: Vendor name
        order_id: Order ID
        items: List of ordered items
        total_amount: Total order amount
    
    Returns:
        True if sent, False otherwise
    """
    
    items_html = ""
    for item in items:
        items_html += f"""
        <tr style="border-bottom: 1px solid #e0e0e0;">
            <td style="padding: 10px; text-align: left;">{item.get('product_name')}</td>
            <td style="padding: 10px; text-align: center;">{item.get('qty')}</td>
            <td style="padding: 10px; text-align: center;">₹{item.get('unit_price')}</td>
            <td style="padding: 10px; text-align: right;">₹{item.get('item_total')}</td>
        </tr>
        """
    
    html_body = f"""
    <html>
        <body style="font-family: Arial, sans-serif; background-color: #f5f5f5; padding: 20px;">
            <div style="max-width: 600px; margin: 0 auto; background-color: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1);">
                
                <h2 style="color: #333; text-align: center;">🥤 Varun Beverages</h2>
                <h3 style="color: #4CAF50; text-align: center;">Order Confirmation</h3>
                
                <hr style="border: none; border-top: 2px solid #e0e0e0; margin: 20px 0;">
                
                <p style="font-size: 16px; color: #333;">Hi <strong>{name}</strong>,</p>
                
                <p style="font-size: 14px; color: #666; line-height: 1.6;">
                    Thank you for your order! Your order has been confirmed and is being processed.
                </p>
                
                <div style="background-color: #e8f5e9; padding: 15px; border-radius: 5px; margin: 15px 0;">
                    <p style="font-size: 13px; color: #333; margin: 0;">
                        <strong>Order ID:</strong> <code style="background-color: #fff; padding: 3px 8px; border-radius: 2px;">{order_id}</code>
                    </p>
                </div>
                
                <h3 style="color: #333;">📦 Order Details</h3>
                
                <table style="width: 100%; border-collapse: collapse; margin: 15px 0;">
                    <thead>
                        <tr style="background-color: #f0f0f0;">
                            <th style="padding: 10px; text-align: left; font-size: 13px;">Product</th>
                            <th style="padding: 10px; text-align: center; font-size: 13px;">Qty</th>
                            <th style="padding: 10px; text-align: center; font-size: 13px;">Price</th>
                            <th style="padding: 10px; text-align: right; font-size: 13px;">Amount</th>
                        </tr>
                    </thead>
                    <tbody>
                        {items_html}
                    </tbody>
                </table>
                
                <div style="background-color: #f9f9f9; padding: 15px; border-radius: 5px; margin-top: 20px;">
                    <p style="font-size: 13px; color: #666; margin: 0;">
                        <strong>Total Amount:</strong> <span style="font-size: 18px; color: #2196F3; font-weight: bold;">₹{total_amount}</span>
                    </p>
                </div>
                
                <hr style="border: none; border-top: 2px solid #e0e0e0; margin: 20px 0;">
                
                <p style="font-size: 14px; color: #666; line-height: 1.6;">
                    Your order will be delivered soon. You can track your order status in your dashboard.
                </p>
                
                <p style="font-size: 12px; color: #999; text-align: center; margin-top: 25px;">
                    © 2025 Varun Beverages. All rights reserved.
                </p>
            </div>
        </body>
    </html>
    """
    
    return send_email(email, f"📦 Order Confirmation - {order_id}", html_body)