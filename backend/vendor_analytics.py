"""
Vendor Performance Analytics Extension
Extends the existing chatbot with performance intelligence capabilities
"""

import sqlite3
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import statistics
import math

DB_PATH = 'bookings.db'

class VendorPerformanceAnalytics:
    """
    Analytics engine that extends the chatbot with performance intelligence
    """
    
    def __init__(self):
        self.health_weights = {
            'sales_trend': 0.30,
            'payment_discipline': 0.25,
            'operational_efficiency': 0.20,
            'engagement_level': 0.15,
            'compliance_status': 0.10
        }
    
    def get_vendor_health_score(self, vendor_id: str) -> Dict:
        """Calculate comprehensive health score for a vendor"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        try:
            # Get vendor basic info
            cursor.execute("SELECT name, email, created_at FROM vendors WHERE vendor_id = ?", (vendor_id,))
            vendor_info = cursor.fetchone()
            
            if not vendor_info:
                return {"error": "Vendor not found"}
            
            # Calculate individual scores
            sales_score = self._calculate_sales_performance(cursor, vendor_id)
            payment_score = self._calculate_payment_discipline(cursor, vendor_id)
            operational_score = self._calculate_operational_efficiency(cursor, vendor_id)
            engagement_score = self._calculate_engagement_level(cursor, vendor_id)
            compliance_score = self._calculate_compliance_status(cursor, vendor_id)
            
            # Calculate weighted health score
            health_score = (
                sales_score * self.health_weights['sales_trend'] +
                payment_score * self.health_weights['payment_discipline'] +
                operational_score * self.health_weights['operational_efficiency'] +
                engagement_score * self.health_weights['engagement_level'] +
                compliance_score * self.health_weights['compliance_status']
            )
            
            # Get performance metrics
            cursor.execute("""
                SELECT 
                    COUNT(*) as total_orders,
                    SUM(total_amount) as total_sales,
                    AVG(total_amount) as avg_order_value,
                    MAX(created_at) as last_order_date
                FROM bookings 
                WHERE vendor_id = ?
            """, (vendor_id,))
            metrics = cursor.fetchone()
            
            # Recent performance (last 30 days)
            cursor.execute("""
                SELECT 
                    COUNT(*) as recent_orders,
                    SUM(total_amount) as recent_sales
                FROM bookings 
                WHERE vendor_id = ? AND created_at >= date('now', '-30 days')
            """, (vendor_id,))
            recent_metrics = cursor.fetchone()
            
            return {
                'vendor_id': vendor_id,
                'name': vendor_info[0],
                'email': vendor_info[1],
                'member_since': vendor_info[2],
                'health_score': round(health_score, 1),
                'health_category': self._get_health_category(health_score),
                'scores': {
                    'sales_performance': round(sales_score, 1),
                    'payment_discipline': round(payment_score, 1),
                    'operational_efficiency': round(operational_score, 1),
                    'engagement_level': round(engagement_score, 1),
                    'compliance_status': round(compliance_score, 1)
                },
                'metrics': {
                    'total_orders': metrics[0] or 0,
                    'total_sales': metrics[1] or 0,
                    'avg_order_value': round(metrics[2] or 0, 2),
                    'last_order_date': metrics[3],
                    'recent_orders': recent_metrics[0] or 0,
                    'recent_sales': recent_metrics[1] or 0
                },
                'recommendations': self._get_recommendations(health_score, sales_score, payment_score)
            }
            
        finally:
            conn.close()
    
    def get_business_overview(self) -> Dict:
        """Get high-level business metrics"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        try:
            # Total active vendors
            cursor.execute("SELECT COUNT(*) FROM vendors WHERE status = 'verified'")
            total_vendors = cursor.fetchone()[0] or 0
            
            # New vendors this month
            cursor.execute("""
                SELECT COUNT(*) FROM vendors 
                WHERE created_at >= date('now', 'start of month')
            """)
            new_vendors = cursor.fetchone()[0] or 0
            
            # Total sales this month
            cursor.execute("""
                SELECT SUM(total_amount) FROM bookings 
                WHERE created_at >= date('now', 'start of month')
                AND payment_status = 'CONFIRMED'
            """)
            monthly_sales = cursor.fetchone()[0] or 0
            
            # Total orders this month
            cursor.execute("""
                SELECT COUNT(*) FROM bookings 
                WHERE created_at >= date('now', 'start of month')
            """)
            monthly_orders = cursor.fetchone()[0] or 0
            
            # Active vendors (ordered in last 30 days)
            cursor.execute("""
                SELECT COUNT(DISTINCT vendor_id) FROM bookings 
                WHERE created_at >= date('now', '-30 days')
            """)
            active_vendors = cursor.fetchone()[0] or 0
            
            return {
                'total_vendors': total_vendors,
                'new_vendors_this_month': new_vendors,
                'monthly_sales': monthly_sales,
                'monthly_orders': monthly_orders,
                'active_vendors': active_vendors,
                'activity_rate': round((active_vendors / total_vendors * 100) if total_vendors > 0 else 0, 1)
            }
            
        finally:
            conn.close()
    
    def get_top_performers(self, limit: int = 10) -> List[Dict]:
        """Get top performing vendors"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT 
                    v.vendor_id,
                    v.name,
                    COUNT(b.id) as order_count,
                    SUM(b.total_amount) as total_sales,
                    AVG(b.total_amount) as avg_order_value
                FROM vendors v
                LEFT JOIN bookings b ON v.vendor_id = b.vendor_id
                WHERE b.created_at >= date('now', '-90 days')
                GROUP BY v.vendor_id, v.name
                HAVING total_sales > 0
                ORDER BY total_sales DESC
                LIMIT ?
            """, (limit,))
            
            performers = []
            for row in cursor.fetchall():
                performers.append({
                    'vendor_id': row[0],
                    'name': row[1],
                    'order_count': row[2],
                    'total_sales': row[3],
                    'avg_order_value': round(row[4], 2)
                })
            
            return performers
            
        finally:
            conn.close()
    
    def get_sales_trends(self, months: int = 6) -> Dict:
        """Get sales trends over time"""
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        try:
            cursor.execute("""
                SELECT 
                    strftime('%Y-%m', created_at) as month,
                    COUNT(*) as orders,
                    SUM(total_amount) as sales,
                    COUNT(DISTINCT vendor_id) as active_vendors
                FROM bookings 
                WHERE created_at >= date('now', '-{} months')
                GROUP BY strftime('%Y-%m', created_at)
                ORDER BY month
            """.format(months))
            
            trends = []
            for row in cursor.fetchall():
                trends.append({
                    'month': row[0],
                    'orders': row[1],
                    'sales': row[2] or 0,
                    'active_vendors': row[3]
                })
            
            # Calculate growth rate
            growth_rate = 0
            if len(trends) >= 2:
                recent_sales = trends[-1]['sales']
                previous_sales = trends[-2]['sales']
                if previous_sales > 0:
                    growth_rate = ((recent_sales - previous_sales) / previous_sales) * 100
            
            return {
                'trends': trends,
                'growth_rate': round(growth_rate, 1),
                'trend_direction': 'up' if growth_rate > 0 else 'down' if growth_rate < 0 else 'stable'
            }
            
        finally:
            conn.close()
    
    def _calculate_sales_performance(self, cursor, vendor_id: str) -> float:
        """Calculate sales performance score (0-100)"""
        # Get last 3 months of sales
        cursor.execute("""
            SELECT SUM(total_amount) as total_sales
            FROM bookings 
            WHERE vendor_id = ? AND created_at >= date('now', '-90 days')
        """, (vendor_id,))
        recent_sales = cursor.fetchone()[0] or 0
        
        # Get previous 3 months for comparison
        cursor.execute("""
            SELECT SUM(total_amount) as total_sales
            FROM bookings 
            WHERE vendor_id = ? 
            AND created_at BETWEEN date('now', '-180 days') AND date('now', '-90 days')
        """, (vendor_id,))
        previous_sales = cursor.fetchone()[0] or 0
        
        if previous_sales == 0:
            return 70 if recent_sales > 0 else 30
        
        growth_rate = (recent_sales - previous_sales) / previous_sales
        
        # Score based on growth
        if growth_rate > 0.2:  # 20%+ growth
            return 100
        elif growth_rate > 0.1:  # 10-20% growth
            return 85
        elif growth_rate > 0:  # Positive growth
            return 70
        elif growth_rate > -0.1:  # Small decline
            return 55
        elif growth_rate > -0.2:  # Moderate decline
            return 35
        else:  # Significant decline
            return 15
    
    def _calculate_payment_discipline(self, cursor, vendor_id: str) -> float:
        """Calculate payment discipline score"""
        cursor.execute("""
            SELECT payment_status, COUNT(*) as count
            FROM bookings 
            WHERE vendor_id = ? AND created_at >= date('now', '-90 days')
            GROUP BY payment_status
        """, (vendor_id,))
        
        payment_stats = dict(cursor.fetchall())
        total_orders = sum(payment_stats.values())
        
        if total_orders == 0:
            return 50
        
        confirmed_orders = payment_stats.get('CONFIRMED', 0)
        payment_rate = confirmed_orders / total_orders
        
        if payment_rate >= 0.95:
            return 100
        elif payment_rate >= 0.85:
            return 80
        elif payment_rate >= 0.70:
            return 60
        elif payment_rate >= 0.50:
            return 40
        else:
            return 20
    
    def _calculate_operational_efficiency(self, cursor, vendor_id: str) -> float:
        """Calculate operational efficiency score"""
        cursor.execute("""
            SELECT delivery_status, COUNT(*) as count
            FROM bookings 
            WHERE vendor_id = ? AND created_at >= date('now', '-90 days')
            GROUP BY delivery_status
        """, (vendor_id,))
        
        delivery_stats = dict(cursor.fetchall())
        total_orders = sum(delivery_stats.values())
        
        if total_orders == 0:
            return 50
        
        delivered_orders = delivery_stats.get('DELIVERED', 0)
        delivery_rate = delivered_orders / total_orders
        
        # Calculate order frequency (orders per month)
        order_frequency = total_orders / 3  # 3 months
        
        # Combined efficiency score
        efficiency_score = (delivery_rate * 70) + min(30, order_frequency * 5)
        return min(100, efficiency_score)
    
    def _calculate_engagement_level(self, cursor, vendor_id: str) -> float:
        """Calculate engagement level score"""
        cursor.execute("""
            SELECT COUNT(*) as recent_orders
            FROM bookings 
            WHERE vendor_id = ? AND created_at >= date('now', '-30 days')
        """, (vendor_id,))
        
        recent_orders = cursor.fetchone()[0] or 0
        
        if recent_orders >= 10:
            return 100
        elif recent_orders >= 5:
            return 80
        elif recent_orders >= 2:
            return 60
        elif recent_orders >= 1:
            return 40
        else:
            return 20
    
    def _calculate_compliance_status(self, cursor, vendor_id: str) -> float:
        """Calculate compliance status score"""
        cursor.execute("SELECT status FROM vendors WHERE vendor_id = ?", (vendor_id,))
        status = cursor.fetchone()
        
        if not status:
            return 0
        
        if status[0] == 'verified':
            return 100
        elif status[0] == 'pending':
            return 50
        else:
            return 20
    
    def _get_health_category(self, score: float) -> str:
        """Get health category based on score"""
        if score >= 80:
            return "Excellent"
        elif score >= 60:
            return "Good"
        elif score >= 40:
            return "Fair"
        else:
            return "Needs Attention"
    
    def _get_recommendations(self, health_score: float, sales_score: float, payment_score: float) -> List[str]:
        """Generate recommendations based on scores"""
        recommendations = []
        
        if health_score < 60:
            recommendations.append("Schedule a business review call to discuss improvement opportunities")
        
        if sales_score < 50:
            recommendations.append("Consider offering promotional campaigns or volume discounts")
            recommendations.append("Analyze product preferences and suggest popular items")
        
        if payment_score < 70:
            recommendations.append("Review payment terms and provide payment support")
            recommendations.append("Set up automated payment reminders")
        
        if health_score >= 80:
            recommendations.append("Excellent performance! Consider expanding product range")
            recommendations.append("Invite to participate in loyalty programs")
        
        return recommendations

# Initialize analytics engine
vendor_analytics = VendorPerformanceAnalytics()