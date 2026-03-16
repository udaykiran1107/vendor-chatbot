"""
SIMPLE MOCK PAYMENT SERVICE - FOR TESTING ONLY
No API keys needed - Perfect for development and testing
"""

import os
import uuid
from dotenv import load_dotenv

load_dotenv()

# ═══════════════════════════════════════════════════════════════════════════════
# MOCK PAYMENT SERVICE (ONLY ONE - FOR TESTING)
# ═══════════════════════════════════════════════════════════════════════════════

class MockPaymentGateway:
    """Simple fake payment gateway for testing"""
    
    # Store mock transactions in memory
    mock_transactions = {}
    
    @staticmethod
    def generate_payment_link(order_id, amount, customer_name, customer_email):
        """
        Generate a fake payment link for testing
        NO API KEYS NEEDED!
        """
        try:
            # Generate fake payment session
            session_id = f"mock_{uuid.uuid4().hex[:12]}"
            
            # Mock payment URL
            payment_url = f"https://mock-payment.test/pay?session={session_id}&order={order_id}&amount={amount}"
            
            print(f"\n✅ MOCK PAYMENT LINK GENERATED:")
            print(f"   Order ID: {order_id}")
            print(f"   Amount: ₹{amount}")
            print(f"   Customer: {customer_name}")
            print(f"   Email: {customer_email}")
            print(f"   Payment URL: {payment_url}\n")
            
            # Store mock transaction
            MockPaymentGateway.mock_transactions[order_id] = {
                "status": "pending",
                "amount": amount,
                "customer_name": customer_name,
                "customer_email": customer_email,
                "session_id": session_id
            }
            
            return payment_url
        
        except Exception as e:
            print(f"❌ Payment Error: {e}")
            return None
    
    @staticmethod
    def get_payment_status(order_id):
        """Check payment status"""
        if order_id in MockPaymentGateway.mock_transactions:
            return MockPaymentGateway.mock_transactions[order_id]
        return None
    
    @staticmethod
    def simulate_payment_success(order_id):
        """For testing: simulate successful payment"""
        if order_id in MockPaymentGateway.mock_transactions:
            MockPaymentGateway.mock_transactions[order_id]["status"] = "success"
            print(f"✅ Payment Marked as SUCCESS for {order_id}")
            return True
        return False


# ═══════════════════════════════════════════════════════════════════════════════
# MAIN FUNCTION - USE THIS IN YOUR CHATBOT
# ═══════════════════════════════════════════════════════════════════════════════

def generate_payment_link(order_id, amount, customer_name, customer_email):
    """
    Generate payment link for testing
    
    Usage in chatbot:
        payment_url = generate_payment_link(
            order_id="ORD-123",
            amount=5000,
            customer_name="Rajesh Kumar",
            customer_email="rajesh@example.com"
        )
        
        if payment_url:
            print(f"💳 Payment Link: {payment_url}")
    """
    gateway = MockPaymentGateway()
    return gateway.generate_payment_link(order_id, amount, customer_name, customer_email)


# ═══════════════════════════════════════════════════════════════════════════════
# TEST THIS FILE
# ═══════════════════════════════════════════════════════════════════════════════

def test_payment():
    """Test payment gateway"""
    print("\n" + "="*70)
    print("🧪 MOCK PAYMENT SERVICE TEST".center(70))
    print("="*70)
    
    # Test data
    test_order_id = f"TEST-{uuid.uuid4().hex[:8].upper()}"
    test_amount = 5000
    test_customer = "Test Vendor"
    test_email = "vendor@test.com"
    
    # Generate payment link
    payment_url = generate_payment_link(
        test_order_id,
        test_amount,
        test_customer,
        test_email
    )
    
    if payment_url:
        print(f"✅ TEST PASSED - Payment link generated!")
        print(f"🔗 Click this link: {payment_url}\n")
        
        # Check transaction storage
        status = MockPaymentGateway.get_payment_status(test_order_id)
        print(f"📊 Transaction Status: {status}\n")
        
        # Simulate payment success
        print("🎬 Simulating payment success...")
        MockPaymentGateway.simulate_payment_success(test_order_id)
        
        status = MockPaymentGateway.get_payment_status(test_order_id)
        print(f"✅ Updated Status: {status}\n")
        
        return True
    else:
        print(f"❌ TEST FAILED - Could not generate payment link\n")
        return False


if __name__ == "__main__":
    test_payment()