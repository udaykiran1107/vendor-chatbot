"""
Email Automation System - Extends the platform with automated performance alerts
"""

import sqlite3
from datetime import datetime, timedelta
from email_service import send_email
from vendor_analytics import vendor_analytics

DB_PATH = 'bookings.db'

class EmailAutomationSystem:
    """
    Automated email system for performance alerts and reports
    """
    
    def __init__(self):
        self.alert_thresholds = {
            'low_performance': 40,  # Health score below 40%
            'payment_overdue': 30,  # Payment pending for 30+ days
            'inactive_vendor': 30,  # No orders for 30+ days
            'high_performer': 90   # Health score above 90%
        }
    
    def send_performance_alerts(self):
        """Send automated performance alerts to vendors"""
        alerts_sent = 0
        
        try:
            # Get all vendors
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            cursor.execute("SELECT vendor_id, name, email FROM vendors WHERE status = 'verified'")
            vendors = cursor.fetchall()
            
            for vendor_id, name, email in vendors:
                # Get vendor health score
                health_data = vendor_analytics.get_vendor_health_score(vendor_id)
                
                if "error" not in health_data:
                    health_score = health_data['health_score']
                    
                    # Low performance alert
                    if health_score < self.alert_thresholds['low_performance']:
                        self._send_low_performance_alert(vendor_id, name, email, health_data)
                        alerts_sent += 1
                    
                    # High performer recognition
                    elif health_score > self.alert_thresholds['high_performer']:
                        self._send_high_performer_recognition(vendor_id, name, email, health_data)
                        alerts_sent += 1
                    
                    # Check for inactive vendors
                    if health_data['metrics']['recent_orders'] == 0:
                        self._send_inactive_vendor_alert(vendor_id, name, email, health_data)
                        alerts_sent += 1
            
            conn.close()
            print(f"📧 Sent {alerts_sent} performance alerts")
            return alerts_sent
            
        except Exception as e:
            print(f"❌ Error sending performance alerts: {e}")
            return 0
    
    def send_weekly_performance_report(self, vendor_id: str = None):
        """Send weekly performance report to vendor(s)"""
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            if vendor_id:
                # Send to specific vendor
                cursor.execute("SELECT vendor_id, name, email FROM vendors WHERE vendor_id = ?", (vendor_id,))
                vendors = cursor.fetchall()
            else:
                # Send to all active vendors
                cursor.execute("SELECT vendor_id, name, email FROM vendors WHERE status = 'verified'")
                vendors = cursor.fetchall()
            
            reports_sent = 0
            
            for vendor_id, name, email in vendors:
                health_data = vendor_analytics.get_vendor_health_score(vendor_id)
                
                if "error" not in health_data:
                    self._send_weekly_report(vendor_id, name, email, health_data)
                    reports_sent += 1
            
            conn.close()
            print(f"📧 Sent {reports_sent} weekly performance reports")
            return reports_sent
            
        except Exception as e:
            print(f"❌ Error sending weekly reports: {e}")
            return 0
    
    def send_business_summary_report(self, recipient_email: str):
        """Send business summary report to management"""
        try:
            # Get business overview
            overview = vendor_analytics.get_business_overview()
            top_performers = vendor_analytics.get_top_performers(10)
            trends = vendor_analytics.get_sales_trends(3)
            
            # Create HTML report
            html_content = self._create_business_summary_html(overview, top_performers, trends)
            
            subject = f"Varun Beverages - Business Summary Report ({datetime.now().strftime('%Y-%m-%d')})"
            
            success = send_email(
                to_email=recipient_email,
                subject=subject,
                html_content=html_content
            )
            
            if success:
                print(f"📧 Business summary report sent to {recipient_email}")
            
            return success
            
        except Exception as e:
            print(f"❌ Error sending business summary: {e}")
            return False
    
    def _send_low_performance_alert(self, vendor_id: str, name: str, email: str, health_data: dict):
        """Send low performance alert email"""
        subject = "🚨 Performance Alert - Action Required"
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="background: #ff4444; color: white; padding: 20px; border-radius: 8px; text-align: center;">
                    <h1>🚨 Performance Alert</h1>
                    <p>Your vendor performance needs immediate attention</p>
                </div>
                
                <div style="padding: 20px; background: #f9f9f9; margin: 20px 0; border-radius: 8px;">
                    <h2>Hello {name},</h2>
                    <p>We've noticed that your performance score has dropped to <strong>{health_data['health_score']}%</strong>, which is below our recommended threshold.</p>
                    
                    <h3>📊 Performance Breakdown:</h3>
                    <ul>
                        <li>Sales Performance: {health_data['scores']['sales_performance']}%</li>
                        <li>Payment Discipline: {health_data['scores']['payment_discipline']}%</li>
                        <li>Operational Efficiency: {health_data['scores']['operational_efficiency']}%</li>
                    </ul>
                    
                    <h3>💡 Recommended Actions:</h3>
                    <ul>
        """
        
        for recommendation in health_data['recommendations']:
            html_content += f"<li>{recommendation}</li>"
        
        html_content += f"""
                    </ul>
                    
                    <p>Our team is here to help you improve. Please contact us or log into your vendor portal for more details.</p>
                    
                    <div style="text-align: center; margin: 20px 0;">
                        <a href="http://127.0.0.1:8787" style="background: #000; color: white; padding: 12px 24px; text-decoration: none; border-radius: 4px;">
                            View Performance Dashboard
                        </a>
                    </div>
                </div>
                
                <div style="text-align: center; color: #666; font-size: 12px;">
                    <p>Varun Beverages - Vendor Performance System</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return send_email(email, subject, html_content)
    
    def _send_high_performer_recognition(self, vendor_id: str, name: str, email: str, health_data: dict):
        """Send high performer recognition email"""
        subject = "🏆 Excellent Performance - Thank You!"
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="background: #10b981; color: white; padding: 20px; border-radius: 8px; text-align: center;">
                    <h1>🏆 Outstanding Performance!</h1>
                    <p>You're one of our top-performing vendors</p>
                </div>
                
                <div style="padding: 20px; background: #f0fdf4; margin: 20px 0; border-radius: 8px;">
                    <h2>Congratulations {name}! 🎉</h2>
                    <p>Your exceptional performance score of <strong>{health_data['health_score']}%</strong> puts you in our elite vendor category.</p>
                    
                    <h3>📊 Your Excellence:</h3>
                    <ul>
                        <li>Total Sales: ₹{health_data['metrics']['total_sales']:,.2f}</li>
                        <li>Total Orders: {health_data['metrics']['total_orders']}</li>
                        <li>Recent Activity: {health_data['metrics']['recent_orders']} orders this month</li>
                    </ul>
                    
                    <p>As a token of our appreciation, you may be eligible for:</p>
                    <ul>
                        <li>🎁 Volume discounts on future orders</li>
                        <li>⚡ Priority customer support</li>
                        <li>📦 Early access to new products</li>
                        <li>🤝 Partnership opportunities</li>
                    </ul>
                    
                    <div style="text-align: center; margin: 20px 0;">
                        <a href="http://127.0.0.1:8787" style="background: #10b981; color: white; padding: 12px 24px; text-decoration: none; border-radius: 4px;">
                            Continue Your Success
                        </a>
                    </div>
                </div>
                
                <div style="text-align: center; color: #666; font-size: 12px;">
                    <p>Varun Beverages - Vendor Excellence Program</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return send_email(email, subject, html_content)
    
    def _send_inactive_vendor_alert(self, vendor_id: str, name: str, email: str, health_data: dict):
        """Send inactive vendor re-engagement email"""
        subject = "👋 We Miss You - Special Offers Inside!"
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="background: #3b82f6; color: white; padding: 20px; border-radius: 8px; text-align: center;">
                    <h1>👋 We Miss You!</h1>
                    <p>Come back and discover what's new</p>
                </div>
                
                <div style="padding: 20px; background: #f8fafc; margin: 20px 0; border-radius: 8px;">
                    <h2>Hello {name},</h2>
                    <p>We noticed you haven't placed an order recently. We'd love to have you back!</p>
                    
                    <h3>🎁 Special Welcome Back Offers:</h3>
                    <ul>
                        <li>💰 10% discount on your next order</li>
                        <li>🚚 Free shipping on orders above ₹5,000</li>
                        <li>📦 New product samples</li>
                        <li>🤝 Dedicated account manager support</li>
                    </ul>
                    
                    <h3>🆕 What's New:</h3>
                    <ul>
                        <li>New product varieties available</li>
                        <li>Improved delivery times</li>
                        <li>Enhanced vendor portal with analytics</li>
                        <li>24/7 customer support</li>
                    </ul>
                    
                    <div style="text-align: center; margin: 20px 0;">
                        <a href="http://127.0.0.1:8787" style="background: #3b82f6; color: white; padding: 12px 24px; text-decoration: none; border-radius: 4px;">
                            Place Your Order Now
                        </a>
                    </div>
                </div>
                
                <div style="text-align: center; color: #666; font-size: 12px;">
                    <p>Varun Beverages - We Value Your Partnership</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return send_email(email, subject, html_content)
    
    def _send_weekly_report(self, vendor_id: str, name: str, email: str, health_data: dict):
        """Send weekly performance report"""
        subject = f"📊 Weekly Performance Report - {datetime.now().strftime('%B %d, %Y')}"
        
        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <div style="background: #000; color: white; padding: 20px; border-radius: 8px; text-align: center;">
                    <h1>📊 Weekly Performance Report</h1>
                    <p>{datetime.now().strftime('%B %d, %Y')}</p>
                </div>
                
                <div style="padding: 20px; background: #f9f9f9; margin: 20px 0; border-radius: 8px;">
                    <h2>Hello {name},</h2>
                    <p>Here's your weekly performance summary:</p>
                    
                    <div style="background: white; padding: 15px; border-radius: 8px; margin: 15px 0;">
                        <h3>🎯 Health Score: {health_data['health_score']}% ({health_data['health_category']})</h3>
                    </div>
                    
                    <h3>📈 This Week's Metrics:</h3>
                    <ul>
                        <li>Recent Orders: {health_data['metrics']['recent_orders']}</li>
                        <li>Recent Sales: ₹{health_data['metrics']['recent_sales']:,.2f}</li>
                        <li>Average Order Value: ₹{health_data['metrics']['avg_order_value']}</li>
                    </ul>
                    
                    <h3>📊 Performance Scores:</h3>
                    <ul>
                        <li>Sales Performance: {health_data['scores']['sales_performance']}%</li>
                        <li>Payment Discipline: {health_data['scores']['payment_discipline']}%</li>
                        <li>Operational Efficiency: {health_data['scores']['operational_efficiency']}%</li>
                    </ul>
                    
                    <div style="text-align: center; margin: 20px 0;">
                        <a href="http://127.0.0.1:8787" style="background: #000; color: white; padding: 12px 24px; text-decoration: none; border-radius: 4px;">
                            View Detailed Analytics
                        </a>
                    </div>
                </div>
                
                <div style="text-align: center; color: #666; font-size: 12px;">
                    <p>Varun Beverages - Weekly Performance Insights</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return send_email(email, subject, html_content)
    
    def _create_business_summary_html(self, overview: dict, top_performers: list, trends: dict) -> str:
        """Create HTML content for business summary report"""
        html = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 800px; margin: 0 auto; padding: 20px;">
                <div style="background: #000; color: white; padding: 20px; border-radius: 8px; text-align: center;">
                    <h1>🥤 Varun Beverages - Business Summary</h1>
                    <p>{datetime.now().strftime('%B %d, %Y')}</p>
                </div>
                
                <div style="padding: 20px; background: #f9f9f9; margin: 20px 0; border-radius: 8px;">
                    <h2>📊 Business Overview</h2>
                    <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px;">
                        <div style="background: white; padding: 15px; border-radius: 8px; text-align: center;">
                            <h3>{overview['total_vendors']}</h3>
                            <p>Total Vendors</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 8px; text-align: center;">
                            <h3>{overview['active_vendors']}</h3>
                            <p>Active Vendors</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 8px; text-align: center;">
                            <h3>₹{overview['monthly_sales']:,.2f}</h3>
                            <p>Monthly Sales</p>
                        </div>
                        <div style="background: white; padding: 15px; border-radius: 8px; text-align: center;">
                            <h3>{overview['monthly_orders']}</h3>
                            <p>Monthly Orders</p>
                        </div>
                    </div>
                </div>
                
                <div style="padding: 20px; background: #f0fdf4; margin: 20px 0; border-radius: 8px;">
                    <h2>🏆 Top Performers</h2>
                    <ol>
        """
        
        for performer in top_performers[:5]:
            html += f"<li><strong>{performer['name']}</strong> - ₹{performer['total_sales']:,.2f} ({performer['order_count']} orders)</li>"
        
        html += f"""
                    </ol>
                </div>
                
                <div style="padding: 20px; background: #eff6ff; margin: 20px 0; border-radius: 8px;">
                    <h2>📈 Sales Trends</h2>
                    <p><strong>Growth Rate: {trends['growth_rate']}% ({trends['trend_direction']})</strong></p>
                    <ul>
        """
        
        for trend in trends['trends'][-3:]:
            html += f"<li>{trend['month']}: ₹{trend['sales']:,.2f} ({trend['orders']} orders)</li>"
        
        html += """
                    </ul>
                </div>
                
                <div style="text-align: center; color: #666; font-size: 12px;">
                    <p>Varun Beverages - Automated Business Intelligence</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        return html

# Initialize email automation system
email_automation = EmailAutomationSystem()