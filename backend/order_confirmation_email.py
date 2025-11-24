"""
ENHANCED ORDER CONFIRMATION EMAIL SERVICE
Sends detailed order confirmation emails to vendors with all order details
"""

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

# Email configuration
SENDER_EMAIL = os.getenv('SENDER_EMAIL', 'allamudiu@gmail.com')
SENDER_PASSWORD = os.getenv('EMAIL_PASSWORD', os.getenv('SENDER_PASSWORD'))
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))

# Company details
COMPANY_NAME = "Varun Beverages"
COMPANY_EMAIL = "support@varanbeverages.com"
COMPANY_PHONE = "+91-XXXXXXXXXX"
COMPANY_ADDRESS = "Varun Beverages Ltd., India"

def generate_order_confirmation_html(vendor_name, vendor_email, order_id, order_items, total_amount, vendor_id=None):
    """
    Generate HTML email body with detailed order information
    
    Args:
        vendor_name: Name of the vendor
        vendor_email: Email of the vendor
        order_id: Unique order ID
        order_items: List of items in the order
        total_amount: Total order amount
        vendor_id: Vendor ID (optional)
    
    Returns:
        HTML string for email body
    """
    
    # Current date and time
    order_date = datetime.now().strftime("%d %B %Y")
    order_time = datetime.now().strftime("%H:%M:%S")
    
    # Build items table
    items_html = ""
    for i, item in enumerate(order_items, 1):
        items_html += f"""
        <tr style="border-bottom: 1px solid #ddd;">
            <td style="padding: 12px; text-align: center;">{i}</td>
            <td style="padding: 12px;">{item.get('product_name', 'N/A')}</td>
            <td style="padding: 12px; text-align: center;">{item.get('size', 'N/A')}</td>
            <td style="padding: 12px; text-align: center;">{item.get('quantity', 0)}</td>
            <td style="padding: 12px; text-align: right;">₹{item.get('price_per_unit', 0)}</td>
            <td style="padding: 12px; text-align: right;"><strong>₹{item.get('total', 0)}</strong></td>
        </tr>
        """
    
    # HTML email template
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Order Confirmation - {COMPANY_NAME}</title>
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                line-height: 1.6;
                color: #333;
                background-color: #f5f5f5;
                margin: 0;
                padding: 0;
            }}
            .container {{
                max-width: 900px;
                margin: 20px auto;
                background-color: #ffffff;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
                overflow: hidden;
            }}
            .header {{
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                padding: 30px;
                text-align: center;
            }}
            .header h1 {{
                margin: 0;
                font-size: 28px;
                font-weight: 600;
            }}
            .header p {{
                margin: 5px 0 0 0;
                opacity: 0.9;
            }}
            .content {{
                padding: 30px;
            }}
            .section {{
                margin-bottom: 30px;
            }}
            .section-title {{
                font-size: 18px;
                font-weight: 600;
                color: #667eea;
                margin-bottom: 15px;
                padding-bottom: 10px;
                border-bottom: 2px solid #667eea;
            }}
            .info-grid {{
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 20px;
                margin-bottom: 20px;
            }}
            .info-box {{
                background-color: #f8f9fa;
                padding: 15px;
                border-radius: 6px;
                border-left: 4px solid #667eea;
            }}
            .info-box-title {{
                font-weight: 600;
                color: #667eea;
                font-size: 12px;
                text-transform: uppercase;
                margin-bottom: 5px;
            }}
            .info-box-content {{
                font-size: 14px;
                color: #333;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 20px;
            }}
            table thead {{
                background-color: #f0f0f0;
                border-bottom: 2px solid #667eea;
            }}
            table th {{
                padding: 12px;
                text-align: left;
                font-weight: 600;
                color: #333;
            }}
            table td {{
                padding: 12px;
            }}
            .total-row {{
                background-color: #f8f9fa;
                font-weight: 600;
                font-size: 16px;
            }}
            .total-row td {{
                padding: 15px 12px;
                border-top: 2px solid #667eea;
            }}
            .amount {{
                color: #28a745;
                font-weight: 700;
                font-size: 20px;
            }}
            .status-badge {{
                display: inline-block;
                background-color: #28a745;
                color: white;
                padding: 8px 16px;
                border-radius: 20px;
                font-size: 12px;
                font-weight: 600;
                text-transform: uppercase;
            }}
            .footer {{
                background-color: #f8f9fa;
                padding: 20px;
                text-align: center;
                border-top: 1px solid #ddd;
                font-size: 12px;
                color: #666;
            }}
            .footer-links {{
                margin-top: 15px;
            }}
            .footer-links a {{
                color: #667eea;
                text-decoration: none;
                margin: 0 10px;
            }}
            .footer-links a:hover {{
                text-decoration: underline;
            }}
            .divider {{
                height: 1px;
                background-color: #eee;
                margin: 20px 0;
            }}
            .note {{
                background-color: #fff3cd;
                border-left: 4px solid #ffc107;
                padding: 15px;
                border-radius: 4px;
                margin-bottom: 20px;
            }}
            .note-title {{
                font-weight: 600;
                color: #856404;
                margin-bottom: 5px;
            }}
            .note-content {{
                color: #856404;
                font-size: 13px;
            }}
            .success-icon {{
                color: #28a745;
                font-size: 48px;
                margin-bottom: 10px;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <!-- Header -->
            <div class="header">
                <div class="success-icon">✓</div>
                <h1>Order Confirmed!</h1>
                <p>Your order has been successfully placed and is being processed</p>
            </div>

            <!-- Content -->
            <div class="content">
                <!-- Order Status Section -->
                <div class="section">
                    <div style="text-align: center; margin-bottom: 20px;">
                        <span class="status-badge">✓ Order Confirmed</span>
                    </div>
                </div>

                <!-- Vendor and Order Info Section -->
                <div class="section">
                    <div class="section-title">Order Information</div>
                    <div class="info-grid">
                        <div class="info-box">
                            <div class="info-box-title">Order ID</div>
                            <div class="info-box-content" style="font-size: 16px; font-weight: bold; color: #667eea;">
                                {order_id}
                            </div>
                        </div>
                        <div class="info-box">
                            <div class="info-box-title">Order Date & Time</div>
                            <div class="info-box-content">
                                {order_date} at {order_time}
                            </div>
                        </div>
                    </div>
                </div>

                <!-- Vendor Details Section -->
                <div class="section">
                    <div class="section-title">Vendor Details</div>
                    <div class="info-grid">
                        <div class="info-box">
                            <div class="info-box-title">Vendor Name</div>
                            <div class="info-box-content">{vendor_name}</div>
                        </div>
                        <div class="info-box">
                            <div class="info-box-title">Email Address</div>
                            <div class="info-box-content">{vendor_email}</div>
                        </div>
                        {f'<div class="info-box"><div class="info-box-title">Vendor ID</div><div class="info-box-content">{vendor_id}</div></div>' if vendor_id else ''}
                    </div>
                </div>

                <!-- Order Items Section -->
                <div class="section">
                    <div class="section-title">Order Items</div>
                    <table>
                        <thead>
                            <tr>
                                <th style="text-align: center; width: 50px;">S.No</th>
                                <th>Product Name</th>
                                <th style="text-align: center;">Size</th>
                                <th style="text-align: center;">Quantity</th>
                                <th style="text-align: right;">Unit Price</th>
                                <th style="text-align: right;">Subtotal</th>
                            </tr>
                        </thead>
                        <tbody>
                            {items_html}
                            <tr class="total-row">
                                <td colspan="5" style="text-align: right; padding-right: 12px;">
                                    <strong>TOTAL AMOUNT:</strong>
                                </td>
                                <td style="text-align: right;">
                                    <span class="amount">₹{total_amount}</span>
                                </td>
                            </tr>
                        </tbody>
                    </table>
                </div>

                <!-- Note Section -->
                <div class="note">
                    <div class="note-title">📋 What Happens Next?</div>
                    <div class="note-content">
                        ✓ Your order has been confirmed and saved in our system.<br>
                        ✓ Our team will process your order within 24 hours.<br>
                        ✓ You will receive delivery details via email shortly.<br>
                        ✓ You can track your order anytime using Order ID: <strong>{order_id}</strong>
                    </div>
                </div>

                <!-- Company Info Section -->
                <div class="section">
                    <div class="section-title">Need Help?</div>
                    <div class="info-grid">
                        <div class="info-box">
                            <div class="info-box-title">Company Email</div>
                            <div class="info-box-content">{COMPANY_EMAIL}</div>
                        </div>
                        <div class="info-box">
                            <div class="info-box-title">Company Phone</div>
                            <div class="info-box-content">{COMPANY_PHONE}</div>
                        </div>
                    </div>
                </div>

                <!-- Important Notes -->
                <div class="divider"></div>
                <div style="background-color: #f0f8ff; padding: 15px; border-radius: 6px; margin-bottom: 20px;">
                    <strong style="color: #0066cc;">Important Notes:</strong>
                    <ul style="margin: 10px 0; padding-left: 20px; color: #333; font-size: 13px;">
                        <li>Please keep this email for your records as it serves as your order receipt.</li>
                        <li>Ensure the delivery address is correct and accessible.</li>
                        <li>For any changes or queries, please contact us within 2 hours of order placement.</li>
                        <li>All prices are inclusive of applicable taxes.</li>
                        <li>Our delivery team will contact you before delivery.</li>
                    </ul>
                </div>
            </div>

            <!-- Footer -->
            <div class="footer">
                <p style="margin: 0 0 10px 0;">
                    <strong>{COMPANY_NAME}</strong> | Bringing Quality Products to Your Doorstep
                </p>
                <p style="margin: 0 0 10px 0;">
                    {COMPANY_ADDRESS}
                </p>
                <div class="footer-links">
                    <a href="https://www.varanbeverages.com">Website</a>
                    <a href="mailto:{COMPANY_EMAIL}">Support</a>
                    <a href="https://www.varanbeverages.com/track">Track Order</a>
                </div>
                <p style="margin: 10px 0 0 0; border-top: 1px solid #ddd; padding-top: 10px;">
                    © {datetime.now().year} {COMPANY_NAME}. All rights reserved.
                </p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return html_body


def send_order_confirmation_email(vendor_email, vendor_name, vendor_id, order_id, order_items, total_amount):
    """
    Send detailed order confirmation email to vendor
    
    Args:
        vendor_email: Email address of vendor
        vendor_name: Name of vendor
        vendor_id: Unique vendor ID
        order_id: Unique order ID
        order_items: List of items in order
        total_amount: Total amount of order
    
    Returns:
        True if email sent successfully, False otherwise
    """
    
    try:
        # Validate inputs
        if not vendor_email or not vendor_name or not order_id:
            print("❌ Missing required information for email")
            return False
        
        print(f"\n📧 Preparing order confirmation email...")
        print(f"   To: {vendor_email}")
        print(f"   Vendor: {vendor_name}")
        print(f"   Order ID: {order_id}")
        
        # Generate HTML content
        html_body = generate_order_confirmation_html(
            vendor_name=vendor_name,
            vendor_email=vendor_email,
            order_id=order_id,
            order_items=order_items,
            total_amount=total_amount,
            vendor_id=vendor_id
        )
        
        # Create email message
        msg = MIMEMultipart('alternative')
        msg['From'] = SENDER_EMAIL
        msg['To'] = vendor_email
        msg['Subject'] = f"Order Confirmed - {order_id} | {COMPANY_NAME}"
        
        # Attach HTML content
        html_part = MIMEText(html_body, 'html')
        msg.attach(html_part)
        
        # Send email
        print(f"📤 Connecting to SMTP server: {SMTP_SERVER}:{SMTP_PORT}")
        
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            # Start TLS encryption
            server.starttls()
            print(f"🔐 TLS connection established")
            
            # Login
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            print(f"✅ Authenticated successfully")
            
            # Send email
            server.send_message(msg)
            print(f"✅ Email sent successfully to {vendor_email}")
            print(f"   Order ID: {order_id}")
            print(f"   Total Amount: ₹{total_amount}")
            print(f"   Items: {len(order_items)}")
        
        return True
    
    except smtplib.SMTPAuthenticationError:
        print(f"❌ SMTP Authentication Error: Invalid email or password")
        print(f"   Make sure EMAIL_PASSWORD is set correctly in .env")
        return False
    
    except smtplib.SMTPException as e:
        print(f"❌ SMTP Error: {str(e)}")
        return False
    
    except Exception as e:
        print(f"❌ Error sending email: {str(e)}")
        return False


def send_order_confirmation_to_admin(order_id, vendor_name, vendor_id, order_items, total_amount):
    """
    Send order notification to admin/company email
    
    Args:
        order_id: Unique order ID
        vendor_name: Name of vendor
        vendor_id: Vendor ID
        order_items: List of items
        total_amount: Total amount
    
    Returns:
        True if email sent successfully, False otherwise
    """
    
    try:
        print(f"\n📧 Preparing admin notification email...")
        
        # Generate admin HTML (simpler version)
        admin_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{ font-family: Arial, sans-serif; color: #333; }}
                .container {{ max-width: 800px; margin: 0 auto; padding: 20px; }}
                .header {{ background-color: #667eea; color: white; padding: 20px; border-radius: 5px; }}
                table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
                th, td {{ padding: 10px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #f0f0f0; }}
                .total {{ font-weight: bold; font-size: 18px; color: #28a745; }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h2>New Order Received - {order_id}</h2>
                </div>
                
                <h3>Order Details</h3>
                <p><strong>Order ID:</strong> {order_id}</p>
                <p><strong>Vendor Name:</strong> {vendor_name}</p>
                <p><strong>Vendor ID:</strong> {vendor_id}</p>
                <p><strong>Order Time:</strong> {datetime.now().strftime('%d %B %Y, %H:%M:%S')}</p>
                
                <h3>Items Ordered</h3>
                <table>
                    <tr>
                        <th>Product</th>
                        <th>Size</th>
                        <th>Quantity</th>
                        <th>Unit Price</th>
                        <th>Total</th>
                    </tr>
        """
        
        for item in order_items:
            admin_html += f"""
                    <tr>
                        <td>{item.get('product_name', 'N/A')}</td>
                        <td>{item.get('size', 'N/A')}</td>
                        <td>{item.get('quantity', 0)}</td>
                        <td>₹{item.get('price_per_unit', 0)}</td>
                        <td>₹{item.get('total', 0)}</td>
                    </tr>
            """
        
        admin_html += f"""
                </table>
                
                <h3>Order Summary</h3>
                <p class="total">Total Amount: ₹{total_amount}</p>
                
                <p><em>Please process this order and update the delivery status.</em></p>
            </div>
        </body>
        </html>
        """
        
        # Create email message
        msg = MIMEMultipart('alternative')
        msg['From'] = SENDER_EMAIL
        msg['To'] = COMPANY_EMAIL
        msg['Subject'] = f"New Order Alert - {order_id} from {vendor_name}"
        
        # Attach HTML
        html_part = MIMEText(admin_html, 'html')
        msg.attach(html_part)
        
        # Send email
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)
            print(f"✅ Admin notification sent to {COMPANY_EMAIL}")
        
        return True
    
    except Exception as e:
        print(f"⚠️ Could not send admin notification: {str(e)}")
        return False


# For testing/debugging
if __name__ == "__main__":
    # Test data
    test_vendor_email = "test@example.com"
    test_vendor_name = "Test Vendor"
    test_vendor_id = "VEN-12345"
    test_order_id = "ORD-ABC12345"
    test_order_items = [
        {
            "product_name": "Pepsi (1L)",
            "size": "1L",
            "quantity": 6,
            "price_per_unit": 500,
            "total": 3000
        },
        {
            "product_name": "Sting (1L)",
            "size": "1L",
            "quantity": 8,
            "price_per_unit": 480,
            "total": 3840
        },
        {
            "product_name": "Lays Potato Chips",
            "size": "Medium",
            "quantity": 10,
            "price_per_unit": 100,
            "total": 1000
        }
    ]
    test_total = 7840
    
    # Generate and print HTML (for testing)
    print("Generating test email HTML...")
    html = generate_order_confirmation_html(
        test_vendor_name,
        test_vendor_email,
        test_order_id,
        test_order_items,
        test_total,
        test_vendor_id
    )
    
    # Save to file for inspection
    with open("test_email.html", "w") as f:
        f.write(html)
    print("✅ Test email HTML saved to test_email.html")
    
    # Uncomment below to send actual email
    # result = send_order_confirmation_email(
    #     test_vendor_email,
    #     test_vendor_name,
    #     test_vendor_id,
    #     test_order_id,
    #     test_order_items,
    #     test_total
    # )