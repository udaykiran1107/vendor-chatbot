"""
ADMIN PANEL FOR VARUN BEVERAGES VENDOR SYSTEM
Provides admin interface to manage vendors, orders, and system settings
"""

import sqlite3
import hashlib
import secrets
from datetime import datetime
from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os

# Admin credentials (you can change these)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "VarunBev2024!"  # Change this to your preferred password

def hash_password(password):
    """Hash password for secure storage"""
    return hashlib.sha256(password.encode()).hexdigest()

def verify_password(password, hashed):
    """Verify password against hash"""
    return hashlib.sha256(password.encode()).hexdigest() == hashed

def create_admin_routes(app):
    """Add admin routes to the Flask app"""
    
    @app.route("/admin")
    def admin_login():
        """Admin login page"""
        if 'admin_logged_in' in session:
            return redirect(url_for('admin_dashboard'))
        
        return '''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Varun Beverages - Admin Panel</title>
            <style>
                body { font-family: Arial, sans-serif; background: #f5f5f5; margin: 0; padding: 50px; }
                .login-container { max-width: 400px; margin: 0 auto; background: white; padding: 40px; border-radius: 10px; box-shadow: 0 4px 20px rgba(0,0,0,0.1); }
                .logo { text-align: center; font-size: 48px; margin-bottom: 20px; }
                h1 { text-align: center; color: #333; margin-bottom: 30px; }
                .form-group { margin-bottom: 20px; }
                label { display: block; margin-bottom: 5px; color: #555; font-weight: bold; }
                input { width: 100%; padding: 12px; border: 2px solid #ddd; border-radius: 5px; font-size: 14px; }
                input:focus { border-color: #007bff; outline: none; }
                .btn { width: 100%; padding: 12px; background: #007bff; color: white; border: none; border-radius: 5px; font-size: 16px; cursor: pointer; }
                .btn:hover { background: #0056b3; }
                .error { color: red; margin-top: 10px; text-align: center; }
            </style>
        </head>
        <body>
            <div class="login-container">
                <div class="logo">🥤</div>
                <h1>Admin Panel</h1>
                <form method="POST" action="/admin/login">
                    <div class="form-group">
                        <label>Username:</label>
                        <input type="text" name="username" required>
                    </div>
                    <div class="form-group">
                        <label>Password:</label>
                        <input type="password" name="password" required>
                    </div>
                    <button type="submit" class="btn">Login</button>
                </form>
                <div class="error" id="error"></div>
            </div>
        </body>
        </html>
        '''
    
    @app.route("/admin/login", methods=["POST"])
    def admin_login_post():
        """Handle admin login"""
        username = request.form.get('username')
        password = request.form.get('password')
        
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('admin_login') + '?error=1')
    
    @app.route("/admin/dashboard")
    def admin_dashboard():
        """Admin dashboard"""
        if 'admin_logged_in' not in session:
            return redirect(url_for('admin_login'))
        
        # Get system stats
        try:
            conn = sqlite3.connect("bookings.db")
            cursor = conn.cursor()
            
            # Count vendors
            cursor.execute("SELECT COUNT(*) FROM vendors")
            vendor_count = cursor.fetchone()[0]
            
            # Count orders
            cursor.execute("SELECT COUNT(*) FROM bookings")
            order_count = cursor.fetchone()[0]
            
            # Total revenue
            cursor.execute("SELECT SUM(total_amount) FROM bookings WHERE payment_status = 'CONFIRMED'")
            total_revenue = cursor.fetchone()[0] or 0
            
            # Recent orders
            cursor.execute('''
                SELECT b.order_id, v.name, b.total_amount, b.payment_status, b.delivery_status, b.created_at
                FROM bookings b
                JOIN vendors v ON b.vendor_id = v.vendor_id
                ORDER BY b.created_at DESC
                LIMIT 10
            ''')
            recent_orders = cursor.fetchall()
            
            conn.close()
            
        except Exception as e:
            print(f"Error getting admin stats: {e}")
            vendor_count = order_count = total_revenue = 0
            recent_orders = []
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Admin Dashboard - Varun Beverages</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 0; background: #f8f9fa; }}
                .header {{ background: #007bff; color: white; padding: 20px; display: flex; justify-content: space-between; align-items: center; }}
                .header h1 {{ margin: 0; }}
                .logout-btn {{ background: rgba(255,255,255,0.2); border: 1px solid white; color: white; padding: 8px 16px; border-radius: 4px; text-decoration: none; }}
                .container {{ padding: 30px; }}
                .stats {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 20px; margin-bottom: 40px; }}
                .stat-card {{ background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); text-align: center; }}
                .stat-number {{ font-size: 36px; font-weight: bold; color: #007bff; }}
                .stat-label {{ color: #666; margin-top: 10px; }}
                .section {{ background: white; padding: 30px; border-radius: 10px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 30px; }}
                .section h2 {{ margin-top: 0; color: #333; }}
                table {{ width: 100%; border-collapse: collapse; }}
                th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background: #f8f9fa; font-weight: bold; }}
                .status-pending {{ color: #ffc107; }}
                .status-confirmed {{ color: #28a745; }}
                .status-shipped {{ color: #17a2b8; }}
                .nav-links {{ margin: 20px 0; }}
                .nav-links a {{ display: inline-block; margin-right: 20px; padding: 10px 20px; background: #007bff; color: white; text-decoration: none; border-radius: 5px; }}
                .nav-links a:hover {{ background: #0056b3; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🥤 Varun Beverages - Admin Dashboard</h1>
                <a href="/admin/logout" class="logout-btn">Logout</a>
            </div>
            
            <div class="container">
                <div class="stats">
                    <div class="stat-card">
                        <div class="stat-number">{vendor_count}</div>
                        <div class="stat-label">Total Vendors</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">{order_count}</div>
                        <div class="stat-label">Total Orders</div>
                    </div>
                    <div class="stat-card">
                        <div class="stat-number">₹{total_revenue:,.2f}</div>
                        <div class="stat-label">Total Revenue</div>
                    </div>
                </div>
                
                <div class="nav-links">
                    <a href="/admin/vendors">Manage Vendors</a>
                    <a href="/admin/orders">Manage Orders</a>
                    <a href="/admin/delivery-status">Update Delivery Status</a>
                </div>
                
                <div class="section">
                    <h2>Recent Orders</h2>
                    <table>
                        <thead>
                            <tr>
                                <th>Order ID</th>
                                <th>Vendor</th>
                                <th>Amount</th>
                                <th>Payment</th>
                                <th>Delivery</th>
                                <th>Date</th>
                            </tr>
                        </thead>
                        <tbody>
                            {"".join([f'''
                            <tr>
                                <td>{order[0]}</td>
                                <td>{order[1]}</td>
                                <td>₹{order[2]:,.2f}</td>
                                <td class="status-{order[3].lower()}">{order[3]}</td>
                                <td>{order[4].replace("_", " ").title()}</td>
                                <td>{order[5][:10] if order[5] else "N/A"}</td>
                            </tr>
                            ''' for order in recent_orders])}
                        </tbody>
                    </table>
                </div>
            </div>
        </body>
        </html>
        '''
    
    @app.route("/admin/logout")
    def admin_logout():
        """Admin logout"""
        session.pop('admin_logged_in', None)
        return redirect(url_for('admin_login'))
    
    @app.route("/admin/delivery-status")
    def admin_delivery_status():
        """Update delivery status page"""
        if 'admin_logged_in' not in session:
            return redirect(url_for('admin_login'))
        
        # Get all orders
        try:
            conn = sqlite3.connect("bookings.db")
            cursor = conn.cursor()
            cursor.execute('''
                SELECT b.order_id, v.name, b.total_amount, b.delivery_status, b.created_at
                FROM bookings b
                JOIN vendors v ON b.vendor_id = v.vendor_id
                ORDER BY b.created_at DESC
            ''')
            orders = cursor.fetchall()
            conn.close()
        except Exception as e:
            print(f"Error getting orders: {e}")
            orders = []
        
        status_options = [
            'ORDER_PLACED', 'PAYMENT_CONFIRMED', 'PROCESSING', 
            'SHIPPED', 'IN_TRANSIT', 'OUT_FOR_DELIVERY', 
            'DELIVERED', 'CANCELLED'
        ]
        
        return f'''
        <!DOCTYPE html>
        <html>
        <head>
            <title>Update Delivery Status - Admin</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 0; padding: 0; background: #f8f9fa; }}
                .header {{ background: #007bff; color: white; padding: 20px; }}
                .header h1 {{ margin: 0; }}
                .container {{ padding: 30px; }}
                .back-btn {{ display: inline-block; margin-bottom: 20px; padding: 10px 20px; background: #6c757d; color: white; text-decoration: none; border-radius: 5px; }}
                table {{ width: 100%; border-collapse: collapse; background: white; }}
                th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background: #f8f9fa; }}
                select {{ padding: 5px; border: 1px solid #ddd; border-radius: 3px; }}
                .update-btn {{ padding: 5px 10px; background: #28a745; color: white; border: none; border-radius: 3px; cursor: pointer; }}
                .update-btn:hover {{ background: #218838; }}
            </style>
        </head>
        <body>
            <div class="header">
                <h1>Update Delivery Status</h1>
            </div>
            
            <div class="container">
                <a href="/admin/dashboard" class="back-btn">← Back to Dashboard</a>
                
                <table>
                    <thead>
                        <tr>
                            <th>Order ID</th>
                            <th>Vendor</th>
                            <th>Amount</th>
                            <th>Current Status</th>
                            <th>Update Status</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>
                        {"".join([f'''
                        <tr>
                            <td>{order[0]}</td>
                            <td>{order[1]}</td>
                            <td>₹{order[2]:,.2f}</td>
                            <td>{order[3].replace("_", " ").title()}</td>
                            <td>
                                <select id="status_{order[0]}">
                                    {"".join([f'<option value="{status}" {"selected" if status == order[3] else ""}>{status.replace("_", " ").title()}</option>' for status in status_options])}
                                </select>
                            </td>
                            <td>
                                <button class="update-btn" onclick="updateStatus('{order[0]}')">Update</button>
                            </td>
                        </tr>
                        ''' for order in orders])}
                    </tbody>
                </table>
            </div>
            
            <script>
                function updateStatus(orderId) {{
                    const newStatus = document.getElementById('status_' + orderId).value;
                    
                    fetch('/admin/update-delivery-status', {{
                        method: 'POST',
                        headers: {{ 'Content-Type': 'application/json' }},
                        body: JSON.stringify({{ order_id: orderId, status: newStatus }})
                    }})
                    .then(response => response.json())
                    .then(data => {{
                        if (data.success) {{
                            alert('Status updated successfully!');
                            location.reload();
                        }} else {{
                            alert('Error updating status: ' + data.error);
                        }}
                    }});
                }}
            </script>
        </body>
        </html>
        '''
    
    @app.route("/admin/update-delivery-status", methods=["POST"])
    def update_delivery_status():
        """Update delivery status API"""
        if 'admin_logged_in' not in session:
            return jsonify({"error": "Unauthorized"}), 401
        
        try:
            data = request.get_json()
            order_id = data.get('order_id')
            new_status = data.get('status')
            
            conn = sqlite3.connect("bookings.db")
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE bookings SET delivery_status = ? WHERE order_id = ?",
                (new_status, order_id)
            )
            conn.commit()
            conn.close()
            
            return jsonify({"success": True})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    # Test the admin system
    print("🔐 ADMIN CREDENTIALS:")
    print(f"   Username: {ADMIN_USERNAME}")
    print(f"   Password: {ADMIN_PASSWORD}")
    print(f"   URL: http://127.0.0.1:8787/admin")