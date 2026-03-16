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
SENDER_PASSWORD = os.getenv('EMAIL_PASSWORD') or os.getenv('SENDER_PASSWORD')
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))

# Company details
COMPANY_NAME = "Varun Beverages"
COMPANY_EMAIL = "support@varunbeverages.com"
COMPANY_PHONE = "+91-XXXXXXXXXX"
COMPANY_ADDRESS = "Varun Beverages Ltd., India"


def generate_order_confirmation_html(vendor_name, vendor_email, order_id, order_items, total_amount, vendor_id=None):
    """
    Generate HTML email body with detailed order information
    """

    # Current date & time
    order_date = datetime.now().strftime("%d %B %Y")
    order_time = datetime.now().strftime("%H:%M:%S")

    # Build items table
    items_html = ""
    for i, item in enumerate(order_items, 1):
        items_html += f"""
        <tr style="border-bottom: 1px solid #ddd;">
            <td style="padding: 12px; text-align: center;">{i}</td>
            <td style="padding: 12px;">{item.get('product_name', 'N/A')}</td>
            <td style="padding: 12px; text-align: center;">{item.get('unit', item.get('size', 'N/A'))}</td>
            <td style="padding: 12px; text-align: center;">{item.get('quantity', 0)}</td>
            <td style="padding: 12px; text-align: right;">₹{item.get('price_per_unit', 0)}</td>
            <td style="padding: 12px; text-align: right;"><strong>₹{item.get('total', 0)}</strong></td>
        </tr>
        """

    # HTML Email template
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background-color: #f5f5f5;
                margin: 0; padding: 0;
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
                color: white; padding: 30px; text-align: center;
            }}
            table {{
                width: 100%; border-collapse: collapse;
            }}
            .total-row td {{
                padding: 15px; border-top: 2px solid #667eea;
            }}
            .amount {{
                color: #28a745; font-weight: bold; font-size: 20px;
            }}
            .footer {{
                background-color: #f8f9fa;
                text-align: center; padding: 20px; font-size: 12px;
            }}
        </style>
    </head>
    <body>
        <div class="container">

            <!-- Header -->
            <div class="header">
                <h1>Order Confirmed!</h1>
                <p>Your order has been successfully placed.</p>
            </div>

            <!-- Order Information -->
            <div style="padding: 30px;">
                <h2 style="color:#667eea;">Order Details</h2>

                <p><strong>Order ID:</strong> {order_id}</p>
                <p><strong>Order Date:</strong> {order_date}, {order_time}</p>

                <h3>Vendor Details</h3>
                <p><strong>Name:</strong> {vendor_name}</p>
                <p><strong>Email:</strong> {vendor_email}</p>
                {f"<p><strong>Vendor ID:</strong> {vendor_id}</p>" if vendor_id else ""}

                <h3>Ordered Items</h3>
                <table>
                    <thead>
                        <tr>
                            <th>S.No</th>
                            <th>Product</th>
                            <th>Size</th>
                            <th>Qty</th>
                            <th>Unit Price</th>
                            <th>Subtotal</th>
                        </tr>
                    </thead>
                    <tbody>
                        {items_html}
                        <tr class="total-row">
                            <td colspan="5" style="text-align:right;"><strong>Total Amount:</strong></td>
                            <td><span class="amount">₹{total_amount}</span></td>
                        </tr>
                    </tbody>
                </table>

                <h3>Need Help?</h3>
                <p>Email: {COMPANY_EMAIL}</p>
                <p>Phone: {COMPANY_PHONE}</p>

            </div>

            <!-- Footer -->
            <div class="footer">
                <p>{COMPANY_NAME} — Bringing Quality Products to Your Doorstep</p>
                <p>{COMPANY_ADDRESS}</p>
                <p>&copy; {datetime.now().year} {COMPANY_NAME}. All rights reserved.</p>
            </div>
        </div>
    </body>
    </html>
    """

    return html_body


def send_order_confirmation_email(vendor_email, vendor_name, vendor_id, order_id, order_items, total_amount):
    """Send detailed order confirmation email to vendor."""
    try:
        if not vendor_email or not vendor_name or not order_id:
            print("❌ Missing details for order confirmation email.")
            return False

        html_body = generate_order_confirmation_html(
            vendor_name, vendor_email, order_id, order_items, total_amount, vendor_id
        )

        msg = MIMEMultipart('alternative')
        msg['From'] = SENDER_EMAIL
        msg['To'] = vendor_email
        msg['Subject'] = f"Order Confirmed - {order_id} | {COMPANY_NAME}"
        msg.attach(MIMEText(html_body, 'html'))

        print(f"📤 Sending email to {vendor_email}...")

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)

        print(f"✅ Email sent successfully!")
        return True

    except smtplib.SMTPAuthenticationError:
        print("❌ SMTP AUTH ERROR – Invalid email/password.")
        return False
    except Exception as e:
        print(f"❌ Email sending error: {e}")
        return False


def send_order_confirmation_to_admin(order_id, vendor_name, vendor_id, order_items, total_amount):
    """Notify admin about a new order."""
    try:
        admin_html = f"""
        <html><body>
        <h2>New Order Received</h2>
        <p><strong>Order ID:</strong> {order_id}</p>
        <p><strong>Vendor:</strong> {vendor_name} ({vendor_id})</p>
        <p><strong>Total Amount:</strong> ₹{total_amount}</p>
        </body></html>
        """

        msg = MIMEMultipart('alternative')
        msg['From'] = SENDER_EMAIL
        msg['To'] = COMPANY_EMAIL
        msg['Subject'] = f"New Order Alert - {order_id}"
        msg.attach(MIMEText(admin_html, 'html'))

        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SENDER_EMAIL, SENDER_PASSWORD)
            server.send_message(msg)

        print("✅ Admin notified.")
        return True

    except Exception as e:
        print(f"⚠️ Admin notification failed: {e}")
        return False
