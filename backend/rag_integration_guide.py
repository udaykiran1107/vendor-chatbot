"""
Integration code to add RAG Vendor Support to your chatbot
Add this to your vendor_chatbot_ENHANCED.py
"""

# ═══════════════════════════════════════════════════════════════
# ADD THESE IMPORTS AT THE TOP OF YOUR FILE
# ═══════════════════════════════════════════════════════════════

from vendor_support_rag import handle_vendor_query

# ═══════════════════════════════════════════════════════════════
# ADD THIS SECTION IN YOUR CHAT MESSAGE HANDLER
# Place it BEFORE the product/cart/order handling code
# ═══════════════════════════════════════════════════════════════

def process_chat_message(message, vendor_id=None):
    """Main chat processor"""
    global current_cart
    msg_lower = message.lower().strip()
    
    # ════════════════════════════════════════════════════════════
    # 🤖 VENDOR SUPPORT - RAG-based FAQ (NEW)
    # ════════════════════════════════════════════════════════════
    
    # Check if this is a vendor support query
    support_keywords = [
        'help', 'faq', 'policy', 'refund', 'return', 'cancel', 'track',
        'how', 'what', 'when', 'where', 'why', 'can i', 'do you',
        'shipping', 'delivery', 'contact', 'dispute', 'issue', 'problem',
        'return', 'exchange', 'damage', 'wrong', 'guide', 'guideline',
        'contact', 'support', 'minimum', 'offer', 'discount', 'loyalty',
        'account', 'payment', 'app', 'login', 'urgent', 'complain',
        'complaint', 'quality', 'expire', 'document', 'license', 'gst'
    ]
    
    # Check if message contains support keywords
    contains_support_keyword = any(keyword in msg_lower for keyword in support_keywords)
    
    # Also respond to explicit help requests
    is_help_request = msg_lower in ['help', 'menu', 'categories', 'show policies', 'faq', 'support']
    
    if contains_support_keyword or is_help_request or msg_lower.startswith('show '):
        print(f"\n🤖 VENDOR SUPPORT QUERY DETECTED: {message}")
        response, suggestions = handle_vendor_query(message, vendor_id)
        print(f"✅ RAG Response: {response[:100]}...")
        return response, suggestions
    
    # ════════════════════════════════════════════════════════════
    # CONTINUE WITH EXISTING CART/ORDER LOGIC
    # ════════════════════════════════════════════════════════════
    
    # Rest of your existing code (cart, orders, products, etc.)
    
    # View cart
    if 'cart' in msg_lower or 'summary' in msg_lower:
        if not current_cart.items:
            return "🛒 Your cart is empty. What would you like to order?", []
        return current_cart.get_summary(), []
    
    # ... rest of your chatbot code ...


# ═══════════════════════════════════════════════════════════════
# EXAMPLE USAGE
# ═══════════════════════════════════════════════════════════════

"""
User says: "What is your refund policy?"
RAG Response:
  ✅ When am I eligible for a refund?
  
  You are eligible for refund in these cases:
  1. Order cancelled within 2 hours of placement (full refund)
  2. Defective/damaged products on delivery (full product refund)
  3. Wrong products delivered (full refund + redelivery)
  4. Order not delivered within promised timeframe (full refund after 7 days)
  5. Quality issues reported within 24 hours of delivery
  
  📂 Category: Refund Policies | Confidence: 98%
  
  Similar Questions:
  1. What is the refund process?
  2. How long does refund take?

---

User says: "How do I return a product?"
RAG Response:
  ✅ How do I return a product?
  
  Return Process:
  1. Go to 'My Orders' → Select product to return
  2. Select reason: Damaged, Wrong Product, or Quality Issue
  3. Upload photos/video if applicable
  4. Submit return request
  5. We schedule pickup (within 2-3 business days)
  6. Once received, refund/replacement is processed
  
  All returns are pre-paid (no cost to you)
  
  📂 Category: Return Policies | Confidence: 97%

---

User says: "help"
RAG Response:
  📋 Available Help Categories:
  
  • 📦 Order Policies
  • 💰 Refund Policies
  • 🔄 Return Policies
  • 🏢 Company Policies
  • 📝 Guidelines
  • 🎁 Vendor Benefits
  • 🔧 Technical Support
  • ❓ General FAQs
  
  You can:
  • Ask any question and I'll find the answer
  • Say 'show [category]' to see all questions in that category
  • Type 'categories' to see this menu again

---

User says: "show order_policies"
RAG Response:
  📚 Order Policies - Available Questions:
  
  1. What is the minimum order value?
  2. How long does it take to process an order?
  3. Can I cancel my order after placing it?
  4. Do you offer special pricing for bulk orders?
  5. How can I track my order?
"""