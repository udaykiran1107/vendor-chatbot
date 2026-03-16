"""
Stripe Integration - Checkout Session Payment Links
For Varun Beverages Vendor Chatbot
Uses proven Stripe checkout.Session method
"""

import stripe
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize Stripe
stripe_api_key = os.getenv('STRIPE_SECRET_KEY', 'sk_test_xxxxx')
stripe.api_key = stripe_api_key

print(f"🔑 Stripe Initialized with API Key: {stripe_api_key[:20]}...")


def generate_stripe_payment_link(order_id, amount, customer_name, customer_email, vendor_id=None):
    """
    Generate Stripe payment checkout session link
    
    Args:
        order_id: Unique order identifier (e.g., "ORD-ABC12345")
        amount: Amount in rupees (e.g., 11590)
        customer_name: Customer/Vendor name
        customer_email: Customer/Vendor email
        vendor_id: Vendor ID for session restoration (optional)
    
    Returns:
        {
            'stripe_session_id': 'cs_test_xxx',
            'order_id': 'ORD-ABC12345',
            'amount': 11590,
            'currency': 'INR',
            'customer_name': 'Jayarm',
            'customer_email': 'jayarm@example.com',
            'payment_url': 'https://checkout.stripe.com/pay/...',
            'status': 'PENDING'
        }
    
    Raises:
        Exception if Stripe API fails
    """
    try:
        print(f"\n💳 Creating Stripe Checkout Session:")
        print(f"   Order ID: {order_id}")
        print(f"   Amount: ₹{amount}")
        print(f"   Customer: {customer_name} ({customer_email})")
        print(f"   Vendor ID: {vendor_id}")
        
        # Prepare metadata - ensure all values are strings
        metadata = {
            'order_id': str(order_id),
            'customer_name': str(customer_name),
            'vendor_email': str(customer_email),
        }
        
        # Only add vendor_id if it's not None or empty
        if vendor_id:
            metadata['vendor_id'] = str(vendor_id)
        
        print(f"   Metadata: {metadata}")
        
        # Create Stripe checkout session
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[
                {
                    'price_data': {
                        'currency': 'inr',
                        'unit_amount': int(amount * 100),  # Convert to paise
                        'product_data': {
                            'name': f'Order {order_id}',
                            'description': f'Order ID: {order_id}',
                        },
                    },
                    'quantity': 1,
                }
            ],
            mode='payment',
            customer_email=customer_email,
            metadata=metadata,
            success_url=f'http://127.0.0.1:8787/payment/success?session_id={{CHECKOUT_SESSION_ID}}',
            cancel_url='http://127.0.0.1:8787/payment/cancel',
        )
        
        print(f"✅ STRIPE CHECKOUT SESSION CREATED:")
        print(f"   Session ID: {checkout_session.id}")
        print(f"   Order ID: {order_id}")
        print(f"   Amount: ₹{amount}")
        print(f"   Payment URL: {checkout_session.url}")
        
        return {
            'stripe_session_id': checkout_session.id,
            'order_id': order_id,
            'amount': amount,
            'currency': 'INR',
            'customer_name': customer_name,
            'customer_email': customer_email,
            'payment_url': checkout_session.url,
            'status': 'PENDING'
        }
    
    except stripe.error.CardError as e:
        # Card was declined
        print(f"❌ Card error: {e.user_message}")
        raise Exception(f"Card error: {e.user_message}")
    
    except stripe.error.RateLimitError as e:
        # Too many requests made to the API too quickly
        print(f"❌ Rate limit error: {e}")
        raise Exception("Too many requests. Please try again later.")
    
    except stripe.error.InvalidRequestError as e:
        # Invalid parameters were supplied to Stripe's API
        print(f"❌ Invalid request error: {e}")
        raise Exception(f"Invalid request: {e}")
    
    except stripe.error.AuthenticationError as e:
        # Authentication with Stripe's API failed
        print(f"❌ Authentication error: {e}")
        raise Exception("Authentication failed. Check your Stripe API key.")
    
    except stripe.error.APIConnectionError as e:
        # Network communication with Stripe failed
        print(f"❌ Connection error: {e}")
        raise Exception("Network error. Please try again.")
    
    except Exception as e:
        # Catch all other errors
        print(f"❌ Unexpected error creating Stripe session: {e}")
        import traceback
        traceback.print_exc()
        raise Exception(f"Payment link generation failed: {str(e)}")
    
    except stripe.error.StripeError as e:
        # Generic Stripe error
        print(f"❌ Stripe error: {e}")
        raise Exception(f"Stripe error: {e}")
    
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        raise Exception(f"Unexpected error: {e}")


def verify_stripe_payment(session_id):
    """
    Verify Stripe payment by session ID
    
    Args:
        session_id: Stripe checkout session ID
    
    Returns:
        {
            'status': 'paid',
            'session_id': 'cs_test_xxx',
            'order_id': 'ORD-ABC12345',
            'customer_name': 'Jayarm',
            'customer_email': 'jayarm@example.com',
            'amount': 11590,
            'payment_intent_id': 'pi_xxx'
        }
    """
    try:
        print(f"\n🔍 Verifying Stripe Payment:")
        print(f"   Session ID: {session_id}")
        
        session = stripe.checkout.Session.retrieve(session_id)
        
        print(f"✅ STRIPE SESSION RETRIEVED:")
        print(f"   Session ID: {session.id}")
        print(f"   Payment Status: {session.payment_status}")
        print(f"   Customer Email: {session.customer_email}")
        
        if session.payment_status == 'paid':
            print(f"✅ Payment confirmed!")
            
            order_id = session.metadata.get('order_id')
            customer_name = session.metadata.get('customer_name')
            
            return {
                'status': 'paid',
                'session_id': session.id,
                'order_id': order_id,
                'customer_name': customer_name,
                'customer_email': session.customer_email,
                'amount': session.amount_total / 100,  # Convert back to rupees
                'payment_intent_id': session.payment_intent
            }
        else:
            print(f"⏳ Payment status: {session.payment_status}")
            return {
                'status': session.payment_status,
                'session_id': session.id,
                'order_id': session.metadata.get('order_id')
            }
    
    except Exception as e:
        print(f"❌ Error retrieving session: {e}")
        raise Exception(f"Could not verify payment: {e}")


# ============================================================
# MOCK PAYMENT GATEWAY (For Testing Without Stripe)
# ============================================================

def generate_mock_payment_link(order_id, amount, customer_name, customer_email):
    """
    Generate mock payment link for testing without Stripe
    """
    
    mock_session_id = f"cs_mock_{order_id}"
    mock_payment_url = f"http://localhost:8787/mock-payment?session_id={mock_session_id}&order_id={order_id}&amount={amount}&name={customer_name}&email={customer_email}"
    
    return {
        'stripe_session_id': mock_session_id,
        'order_id': order_id,
        'amount': amount,
        'currency': 'INR',
        'customer_name': customer_name,
        'customer_email': customer_email,
        'payment_url': mock_payment_url,
        'status': 'MOCK',
        'note': 'This is a mock payment link for testing. Configure STRIPE_SECRET_KEY to use real payments.'
    }


# ============================================================
# TEST FUNCTION
# ============================================================

def test_stripe_integration():
    """Test Stripe integration"""
    
    print("\n" + "="*70)
    print("🧪 STRIPE INTEGRATION TEST")
    print("="*70)
    
    if stripe_api_key == 'sk_test_xxxxx':
        print("⚠️  STRIPE_SECRET_KEY not configured properly in .env")
        print("   Using mock payment links for testing")
        
        result = generate_mock_payment_link(
            "ORD-TEST123",
            11590,
            "Test Vendor",
            "test@example.com"
        )
    else:
        print("✅ Stripe configured!")
        print(f"   API Key: {stripe_api_key[:20]}...")
        
        try:
            result = generate_stripe_payment_link(
                "ORD-TEST123",
                11590,
                "Test Vendor",
                "test@example.com"
            )
        except Exception as e:
            print(f"❌ Error: {e}")
            result = None
    
    if result:
        print(f"\n✅ TEST PASSED")
        print(f"   Payment URL: {result.get('payment_url')}")
        print(f"   Session ID: {result.get('stripe_session_id')}")
        print(f"   Status: {result.get('status')}")
    else:
        print(f"\n❌ TEST FAILED")
    
    print("="*70 + "\n")
    
    return result


# Run test if executed directly
if __name__ == "__main__":
    test_stripe_integration()