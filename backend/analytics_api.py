"""
Analytics API Endpoints - Extends the existing Flask app with performance analytics
"""

from flask import Blueprint, jsonify, request
from datetime import datetime
from vendor_analytics import vendor_analytics

# Create analytics blueprint
analytics_bp = Blueprint('analytics', __name__, url_prefix='/api/analytics')

@analytics_bp.route('/vendor/<vendor_id>/health', methods=['GET'])
def get_vendor_health(vendor_id):
    """Get health score and performance metrics for a specific vendor"""
    try:
        health_data = vendor_analytics.get_vendor_health_score(vendor_id)
        
        if "error" in health_data:
            return jsonify({
                'success': False,
                'error': health_data['error']
            }), 404
        
        return jsonify({
            'success': True,
            'data': health_data
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@analytics_bp.route('/business/overview', methods=['GET'])
def get_business_overview():
    """Get high-level business metrics"""
    try:
        overview = vendor_analytics.get_business_overview()
        
        return jsonify({
            'success': True,
            'data': overview
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@analytics_bp.route('/vendors/top-performers', methods=['GET'])
def get_top_performers():
    """Get top performing vendors"""
    try:
        limit = request.args.get('limit', 10, type=int)
        performers = vendor_analytics.get_top_performers(limit)
        
        return jsonify({
            'success': True,
            'data': performers
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@analytics_bp.route('/sales/trends', methods=['GET'])
def get_sales_trends():
    """Get sales trends over time"""
    try:
        months = request.args.get('months', 6, type=int)
        trends = vendor_analytics.get_sales_trends(months)
        
        return jsonify({
            'success': True,
            'data': trends
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@analytics_bp.route('/reports/performance', methods=['GET'])
def get_performance_report():
    """Get comprehensive performance report"""
    try:
        # Get business overview
        overview = vendor_analytics.get_business_overview()
        
        # Get top performers
        top_performers = vendor_analytics.get_top_performers(5)
        
        # Get sales trends
        trends = vendor_analytics.get_sales_trends(3)
        
        report = {
            'generated_at': str(datetime.now()),
            'business_overview': overview,
            'top_performers': top_performers,
            'sales_trends': trends,
            'summary': {
                'total_vendors': overview['total_vendors'],
                'monthly_growth': trends['growth_rate'],
                'activity_rate': overview['activity_rate']
            }
        }
        
        return jsonify({
            'success': True,
            'data': report
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500