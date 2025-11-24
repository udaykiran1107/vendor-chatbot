"""
ULTIMATE VENDOR CHATBOT - BEST OF BOTH WORLDS
Combines all best features from both versions
With advanced multi-item parsing, RAG support, and AI-powered responses
"""

import os
from dotenv import load_dotenv
from openai import OpenAI
from order_confirmation_email import send_order_confirmation_email
from difflib import SequenceMatcher
from cashfree_service import generate_payment_link

# RAG support (optional – graceful failure)
try:
    from rag_service import rag_service
except Exception:
    rag_service = None

# RAG vendor support (optional – graceful failure)
try:
    from vendor_support_rag import handle_vendor_query
except Exception:
    handle_vendor_query = None

import product_utils
from web_scraper import get_scraper, FALLBACK_PRODUCTS
from models import save_booking, get_vendor
import uuid
import sqlite3
import re

load_dotenv()

api_key = os.getenv('OPENAI_API_KEY') or os.getenv('CHROMA_OPENAI_API_KEY')
if not api_key:
    raise RuntimeError("OpenAI API key not found")

client = OpenAI(api_key=api_key)

# ═══════════════════════════════════════════════════════════════════════════════
# PRODUCT CONFIGURATION
# ═══════════════════════════════════════════════════════════════════════════════

PRODUCT_MAP = {
    "pepsi": ["pepsi"],
    "7up": ["7up", "7 up", "seven up"],
    "mountain dew": ["mountain dew", "dew", "m dew", "mountan du"],
    "mirinda": ["mirinda"],
    "aquafina water": ["aquafina", "water", "aqua fina", "bottle water"],
    "sting": ["sting"],
    "miranda": ["miranda"],
    "lays potato chips": ["lays", "lay's", "chips", "lay"],
    "kurkure snacks": ["kurkure"],
    "doritos": ["doritos"],
    "quaker oats": ["quaker", "oats"],
    "tropicana juices": ["tropicana", "juice"],
}

PRODUCT_RATES = {
    "pepsi": {"variants": {"1L": 500, "2L": 900, "5L": 1800}, "crate_size": 24, "crate_price": 520, "default_size": "1L"},
    "7up": {"variants": {"1L": 480, "2L": 850, "5L": 1700}, "crate_size": 24, "crate_price": 520, "default_size": "1L"},
    "mountain dew": {"variants": {"1L": 520, "2L": 920, "5L": 1850}, "crate_size": 24, "crate_price": 540, "default_size": "1L"},
    "mirinda": {"variants": {"1L": 450, "2L": 800, "5L": 1600}, "crate_size": 24, "crate_price": 500, "default_size": "1L"},
    "sting": {"variants": {"1L": 480, "2L": 850, "5L": 1700}, "crate_size": 24, "crate_price": 480, "default_size": "1L"},
    "miranda": {"variants": {"1L": 450, "2L": 800, "5L": 1600}, "crate_size": 24, "crate_price": 500, "default_size": "1L"},
    "aquafina water": {"variants": {"1L": 80, "2L": 150, "5L": 350}, "crate_size": 12, "crate_price": 150, "default_size": "2L"},
    "lays potato chips": {"variants": {"small": 50, "medium": 100, "large": 150}, "crate_size": 48, "crate_price": 900, "default_size": "medium"},
    "kurkure snacks": {"variants": {"small": 40, "medium": 80, "large": 120}, "crate_size": 36, "crate_price": 650, "default_size": "medium"},
    "doritos": {"variants": {"small": 60, "medium": 120, "large": 180}, "crate_size": 24, "crate_price": 850, "default_size": "medium"},
    "quaker oats": {"variants": {"500g": 150, "1kg": 280, "5kg": 1300}, "crate_size": 24, "crate_price": 1100, "default_size": "1kg"},
    "tropicana juices": {"variants": {"1L": 150, "2L": 280, "5L": 650}, "crate_size": 12, "crate_price": 600, "default_size": "1L"},
}

UNIT_KEYWORDS = ["crate", "crates", "box", "boxes", "pack", "packs", "carton", "cartons", "can", "cans", "unit", "units"]

SUPPORT_KEYWORDS = [
    'help', 'faq', 'policy', 'refund', 'return', 'cancel', 'track',
    'how', 'what', 'when', 'where', 'why', 'can i', 'do you',
    'shipping', 'delivery', 'contact', 'dispute', 'issue', 'problem',
    'exchange', 'damage', 'wrong', 'guide', 'guideline', 'minimum',
    'offer', 'discount', 'loyalty', 'account', 'payment', 'app',
    'login', 'complaint', 'quality', 'expire', 'document', 'gst',
    'terms', 'condition', 'privacy', 'security', 'urgent'
]

SYSTEM_PROMPT = """You are a friendly and helpful vendor assistant for Varun Beverages.
Always greet vendors warmly, guide them through ordering, and respond naturally.
Be professional but friendly. Help them with product information and orders."""

FUZZY_MATCH_THRESHOLD = 0.6

# ═══════════════════════════════════════════════════════════════════════════════
# ORDER CART MANAGEMENT
# ═══════════════════════════════════════════════════════════════════════════════

class OrderCart:
    """Manage order cart for current session"""
    
    def __init__(self):
        self.items = []
        self.total_amount = 0
        self.confirmed = False
    
    def add_item(self, product_name, quantity, size=None):
        """Add item to cart"""
        product_key = None
        
        for key, variants in PRODUCT_MAP.items():
            if product_name.lower() in variants:
                product_key = key
                break
        
        if not product_key:
            return False, f"Product '{product_name}' not found in our catalog"
        
        product_info = PRODUCT_RATES.get(product_key)
        if not product_info:
            return False, f"Price info not available for {product_name}"
        
        if not size:
            size = product_info.get("default_size", "1L")
        
        if size not in product_info.get("variants", {}):
            available = list(product_info.get("variants", {}).keys())
            return False, f"Size '{size}' not available. Available: {', '.join(available)}"
        
        price_per_unit = product_info["variants"][size]
        total = price_per_unit * quantity
        
        self.items.append({
            "product_name": product_name.title(),
            "product_key": product_key,
            "quantity": quantity,
            "size": size,
            "price_per_unit": price_per_unit,
            "total": total
        })
        
        self._calculate_total()
        return True, f"✅ Added {quantity} crates of {product_name.title()} ({size})"
    
    def clear(self):
        """Clear cart"""
        self.items = []
        self.total_amount = 0
        self.confirmed = False
    
    def _calculate_total(self):
        """Calculate total amount"""
        self.total_amount = sum(item["total"] for item in self.items)
    
    def get_summary(self):
        """Get formatted order summary"""
        if not self.items:
            return "🛒 Your cart is empty"
        
        summary = "📦 **ORDER SUMMARY:**\n\n"
        for i, item in enumerate(self.items, 1):
            summary += f"{i}. {item['product_name']} ({item['size']})\n"
            summary += f"   Quantity: {item['quantity']} crates\n"
            summary += f"   Price per unit: ₹{item['price_per_unit']}\n"
            summary += f"   Subtotal: {item['quantity']} × ₹{item['price_per_unit']} = ₹{item['total']}\n\n"
        
        summary += "─" * 50 + "\n"
        summary += f"**💰 TOTAL AMOUNT: ₹{self.total_amount}**\n\n"
        summary += "Is this correct? Please say **YES** to confirm or **NO** to change."
        return summary

current_cart = OrderCart()

# ═══════════════════════════════════════════════════════════════════════════════
# ADVANCED ORDER PARSING WITH FUZZY MATCHING
# ═══════════════════════════════════════════════════════════════════════════════

def fuzzy_match_product(mention, product_map):
    """Find best matching product using fuzzy matching"""
    mention = mention.lower().strip()
    
    # Exact match first
    for key, variants in product_map.items():
        if mention in variants:
            return key
    
    # Fuzzy match
    best_match = None
    best_score = FUZZY_MATCH_THRESHOLD
    
    for key, variants in product_map.items():
        for variant in variants:
            ratio = SequenceMatcher(None, mention, variant).ratio()
            if ratio > best_score:
                best_score = ratio
                best_match = key
    
    return best_match

def parse_single_order_segment(segment, product_map):
    """Parse a single order segment (one product)"""
    segment = segment.lower().strip()
    
    if not segment:
        return None
    
    # Remove unit words
    units_pattern = r'\b(crates?|boxes?|packs?|cartons?|cans?|units?)\s+(?:of\s+)?'
    segment_cleaned = re.sub(units_pattern, '', segment).strip()
    
    # Extract quantity
    quantity_match = re.match(r'^(\d+)\s+(.+)', segment_cleaned)
    if not quantity_match:
        return None
    
    quantity = int(quantity_match.group(1))
    rest = quantity_match.group(2).strip()
    
    # Extract size
    size_match = re.search(r'(\d+\s*L|small|medium|large|500g|1kg|5kg)', rest)
    size = size_match.group(1).replace(' ', '') if size_match else None
    
    # Get product mention
    if size_match:
        product_mention = re.sub(r'\d+\s*L|small|medium|large|500g|1kg|5kg', '', rest).strip()
    else:
        product_mention = rest
    
    product_mention = re.sub(r'\s+', ' ', product_mention).strip()
    
    if not product_mention:
        return None
    
    # Find matching product
    product_key = fuzzy_match_product(product_mention, product_map)
    
    if not product_key:
        return None
    
    return {
        'product': product_mention,
        'product_key': product_key,
        'quantity': quantity,
        'size': size
    }

def parse_multiple_orders(message, product_map):
    """Parse multiple order items from message (ALL FORMATS)"""
    message = message.lower()
    orders = []
    
    # Split by delimiters: "and", ",", "&"
    segments = re.split(r'\s+and\s+|,\s*|\s*&\s*', message)
    
    for segment in segments:
        order = parse_single_order_segment(segment, product_map)
        if order:
            orders.append(order)
    
    return orders

def extract_order_request(message):
    """Legacy single-item order extraction (for backward compatibility)"""
    message = message.lower()
    
    quantity_match = re.search(r'(\d+)\s+(?:crates?\s+(?:of\s+)?)?(\w+)', message)
    if not quantity_match:
        return None, None, None
    
    quantity = int(quantity_match.group(1))
    product_mention = quantity_match.group(2)
    
    # Find actual product
    product_found = None
    for key, variants in PRODUCT_MAP.items():
        if product_mention in variants:
            product_found = product_mention
            break
    
    if not product_found:
        product_found = product_mention
    
    # Extract size
    size_match = re.search(r'(\d+)\s*L(?:iter)?', message)
    size = f"{size_match.group(1)}L" if size_match else None
    
    return product_found, quantity, size

def extract_multi_orders_old(text):
    """Old multi-order extraction (backward compatibility)"""
    text = text.lower()
    orders = []
    parts = re.split(r" and |,|&|\.", text)

    for part in parts:
        part = part.strip()
        if not part:
            continue

        qty_match = re.search(r"\b(\d+)\b", part)
        if not qty_match:
            continue

        qty = int(qty_match.group(1))
        product_found = None
        for product, variants in PRODUCT_MAP.items():
            for v in variants:
                if v in part:
                    product_found = product
                    break
            if product_found:
                break

        if product_found:
            orders.append({"product": product_found, "quantity": qty})

    return orders

# ═══════════════════════════════════════════════════════════════════════════════
# MAIN CHATBOT FUNCTION
# ═══════════════════════════════════════════════════════════════════════════════

def process_vendor_message(user_message, vendor_id=None, session_id=None, chat_history=None):
    """
    Ultimate vendor chatbot with all best features combined
    
    Features:
    ✅ RAG vendor support (policies, FAQs)
    ✅ Advanced multi-item order parsing
    ✅ Fuzzy product matching
    ✅ Smart error handling
    ✅ AI-powered responses
    ✅ Email confirmation
    ✅ Product search
    ✅ Cart management
    """
    
    if chat_history is None:
        chat_history = []

    msg_text = (user_message or "").strip()
    msg_lower = msg_text.lower()

    # ═════════════════════════════════════════════════════════════════════════════
    # 1. VENDOR SUPPORT QUERIES (RAG) - HIGHEST PRIORITY
    # ═════════════════════════════════════════════════════════════════════════════
    
    if handle_vendor_query:
        contains_support_keyword = any(keyword in msg_lower for keyword in SUPPORT_KEYWORDS)
        is_help_request = msg_lower in ['help', 'menu', 'categories', 'show policies', 'faq', 'support']
        
        if contains_support_keyword or is_help_request or msg_lower.startswith('show '):
            print(f"🤖 VENDOR SUPPORT QUERY: {msg_text}")
            try:
                response, suggestions = handle_vendor_query(msg_text, vendor_id)
                print(f"✅ RAG Response triggered")
                return response, suggestions
            except Exception as e:
                print(f"⚠️ RAG error: {e}, falling back to regular response")
                pass

    # ═════════════════════════════════════════════════════════════════════════════
    # 2. CART OPERATIONS
    # ═════════════════════════════════════════════════════════════════════════════
    
    if 'cart' in msg_lower or 'summary' in msg_lower:
        if not current_cart.items:
            return "🛒 Your cart is empty. What would you like to order?", []
        return current_cart.get_summary(), []
    
    # ═════════════════════════════════════════════════════════════════════════════
    # 3. ORDER CONFIRMATION (YES RESPONSE)
    # ═════════════════════════════════════════════════════════════════════════════
    
    if msg_lower in ['yes', 'confirm', 'okay', 'ok', 'proceed', 'checkout', 'yep', 'yeah']:
        if not current_cart.items:
            return "❌ Your cart is empty. Please add items first.", []
        
        if not vendor_id:
            return "❌ Please login first to place an order.", []
        
        try:
            vendor = get_vendor(vendor_id)
        except Exception:
            vendor = None
        
        if not vendor:
            return "❌ Vendor not found. Please login again.", []
        
        if not vendor.get("is_verified"):
            return "❌ Your account is not verified. Please verify first.", []
        
        # Save all items
        order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
        
        for item in current_cart.items:
            try:
                save_booking(vendor_id, item['product_name'], "", item['quantity'])
            except Exception as e:
                return f"❌ Error saving order: {e}", []
        
        # Build confirmation
        response = "✅ **ORDER CONFIRMED!**\n\n"
        response += f"📋 **Order ID:** {order_id}\n\n"
        response += "**Items:**\n"
        
        for i, item in enumerate(current_cart.items, 1):
            response += f"{i}. {item['product_name']} ({item['size']})\n"
            response += f"   {item['quantity']} crates × ₹{item['price_per_unit']} = ₹{item['total']}\n"
        
        response += "\n" + "─" * 50 + "\n"
        response += f"**💰 Total Amount: ₹{current_cart.total_amount}**\n\n"
        response += "✅ Your order has been successfully placed!\n"
        
        # Send email
        print(f"📧 Sending order confirmation email...")
        try:
            email_order_items = []
            for item in current_cart.items:
                email_order_items.append({
                    'product_name': item['product_name'],
                    'quantity': item['quantity'],
                    'size': item['size'],
                    'price_per_unit': item['price_per_unit'],
                    'total': item['total']
                })
            
            email_sent = send_order_confirmation_email(
                vendor_email=vendor.get("email"),
                vendor_name=vendor.get("name"),
                vendor_id=vendor_id,
                order_id=order_id,
                order_items=email_order_items,
                total_amount=current_cart.total_amount
            )
            
            if email_sent:
                print(f"✅ Email sent to {vendor.get('email')}")
                response += "📧 **Order confirmation email sent!**\n\n"
            else:
                print(f"⚠️ Email could not be sent")
                response += "⚠️ **Email notification failed but order saved.**\n\n"
        
        except Exception as e:
            print(f"⚠️ Email error: {e}")
            response += "⚠️ **Email notification failed but order saved.**\n\n"

        # === PAYMENT LINK (ADDED) ===
        try:
            payment_url = generate_payment_link(
                order_id,
                current_cart.total_amount,
                vendor.get("name"),
                vendor.get("email")
            )

            if payment_url:
                response += f"\n💳 **Please complete your payment:**\n{payment_url}\n"
            else:
                response += "\n⚠️ Payment link generation failed."
        except Exception as e:
            print(f"⚠️ Payment link error: {e}")
            response += "\n⚠️ Payment link generation failed."
        
        response += "Thank you for ordering from Varun Beverages! 🥤"
        current_cart.clear()
        return response, []
    
    # ═════════════════════════════════════════════════════════════════════════════
    # 4. CANCEL/CLEAR CART
    # ═════════════════════════════════════════════════════════════════════════════
    
    if 'cancel' in msg_lower or 'clear' in msg_lower:
        if current_cart.items:
            current_cart.clear()
            return "🗑️ Cart cleared. What else can I help you with?", []
        return "Your cart is already empty.", []
    
    # ═════════════════════════════════════════════════════════════════════════════
    # 5. SHOW PRODUCTS
    # ═════════════════════════════════════════════════════════════════════════════
    
    if 'product' in msg_lower or 'catalog' in msg_lower or 'menu' in msg_lower or 'show product' in msg_lower:
        response = "📦 **Available Products with Prices:**\n\n"
        
        for key, product_info in PRODUCT_RATES.items():
            product_name = key.title()
            response += f"**{product_name}**\n"
            response += "Sizes & Prices:\n"
            
            for size, price in product_info.get("variants", {}).items():
                response += f"  • {size} - ₹{price}\n"
            
            response += "\n"
        
        response += "**How to order (examples):**\n"
        response += "- 'I want 6 crates of pepsi'\n"
        response += "- '6 pepsi and 8 sting and 10 lays'\n"
        response += "- '10 pepsi, 7UP, sting'\n"
        response += "- 'Add 5 lays 2L to cart'\n"
        response += "\nThen say 'YES' to confirm\n"
        
        return response, []
    
    # ═════════════════════════════════════════════════════════════════════════════
    # 6. ADVANCED MULTI-ITEM ORDER PARSING (NEW FEATURE)
    # ═════════════════════════════════════════════════════════════════════════════
    
    is_order_message = any(keyword in msg_lower for keyword in [
        'want', 'need', 'order', 'buy', 'crates', 'boxes', 'packs',
        'i want', 'i need', 'can i order', 'i would like', 'add', 'get me'
    ])
    
    if is_order_message:
        # Try advanced multi-item parsing first
        orders = parse_multiple_orders(msg_text, PRODUCT_MAP)
        
        if orders:
            response = ""
            success_count = 0
            failed_items = []
            
            # Process each order
            for order in orders:
                product_name = order.get('product')
                quantity = order.get('quantity')
                size = order.get('size')
                
                success, msg = current_cart.add_item(product_name, quantity, size)
                
                if success:
                    response += f"✅ {msg}\n"
                    success_count += 1
                else:
                    response += f"⚠️ {msg}\n"
                    failed_items.append(product_name)
            
            # Show cart if anything added
            if current_cart.items:
                response += "\n" + current_cart.get_summary()
                return response, []
            else:
                return response, []
    
    # ═════════════════════════════════════════════════════════════════════════════
    # 7. GREETINGS
    # ═════════════════════════════════════════════════════════════════════════════
    
    greetings = {"hi", "hii", "hello", "hey", "hiya"}
    if msg_lower in greetings:
        scraper = get_scraper()
        products = scraper.get_all_products() or FALLBACK_PRODUCTS

        by_cat = {}
        for p in products:
            cat = p.get("category", "Other")
            by_cat.setdefault(cat, []).append(p)

        lines = ["👋 Welcome to Varun Beverages Vendor Portal!\n"]
        lines.append("📦 Here are our available products:\n")
        
        for cat, items in by_cat.items():
            lines.append(f"\n**{cat.capitalize()}:**")
            for it in items[:5]:
                lines.append(f"  • {it.get('name')}")
        
        lines.append("\n\nYou can:")
        lines.append("- Say 'show products' to see all items with prices")
        lines.append("- Say 'I want 5 crates of Pepsi' to order")
        lines.append("- Say 'view cart' to see your cart")
        lines.append("- Say 'yes' to confirm your order")
        lines.append("- Say 'help' for policies and FAQs")
        
        return "\n".join(lines), []

       # ═════════════════════════════════════════════════════════════════════════════
    # 8. PRODUCT SEARCH  (GROUPED BY CATEGORY)
    # ═════════════════════════════════════════════════════════════════════════════

    if 'product' in msg_lower or 'catalog' in msg_lower or 'menu' in msg_lower or 'show product' in msg_lower:
        scraper = get_scraper()
        products = scraper.get_all_products() or FALLBACK_PRODUCTS

        by_cat = {}
        for p in products:
            cat = p.get("category", "Other")
            by_cat.setdefault(cat, []).append(p)

        response = "📦 **Available Products Grouped by Category:**\n"
        for cat in sorted(by_cat):
            response += f"\n**{cat.title()}**\n"
            for it in by_cat[cat]:
                response += f"   • {it.get('name')}\n"
        response += ("\nSay 'order 5 <product>' or 'show best sellers in beverages'.")
        return response, []

    # ═════════════════════════════════════════════════════════════════════════════
    # 9. BEST SELLERS
    # ═════════════════════════════════════════════════════════════════════════════

    if 'best sellers' in msg_lower or 'best selling' in msg_lower:
        cat = None
        m = re.search(r'best (?:sellers|selling) (?:products\s*)?(?:in|of)?\s*(\w+)?', msg_lower)
        if m:
            cat = m.group(1)
        from models import get_best_selling_products
        bests = get_best_selling_products(category=cat)
        if bests:
            response = f"🔥 **Best Selling Products{' in ' + cat.title() if cat else ''}:**\n"
            for idx, p in enumerate(bests, 1):
                response += f"{idx}. {p['product_name']} – {p['total']} ordered\n"
            return response, []
        else:
            return "No best seller data found for this category.", []

    # ═════════════════════════════════════════════════════════════════════════════
    # 10. ORDER HISTORY
    # ═════════════════════════════════════════════════════════════════════════════

    if any(kw in msg_lower for kw in ["order history", "my orders", "my order history", "show my order history", "my transactions"]):
        if not vendor_id:
            return "❌ Please login first to view your order history.", []
        from models import list_bookings
        bookings = list_bookings(vendor_id)
        if not bookings:
            return "📝 No orders found for your account.", []
        response = "📜 **Your Order History:**\n\n"
        for order in bookings:
            response += (
                f"- Order ID: {order.get('order_id', 'N/A')}\n"
                f"   Date: {order.get('created_at', 'N/A')}\n"
                f"   Product: {order.get('product_name', '')}\n"
                f"   Quantity: {order.get('qty', '')}\n"
                f"   Price: ₹{order.get('price', 'N/A')}\n"
                "----------\n"
            )
        response += "To view details for a specific order, say: 'Show order <OrderID>'"
        return response, []

    # ═════════════════════════════════════════════════════════════════════════════
    # 11. SPECIFIC ORDER DETAILS
    # ═════════════════════════════════════════════════════════════════════════════

    match = re.match(r"show order (\w+)", msg_lower)
    if match and vendor_id:
        order_id = match.group(1).upper()
        from models import list_bookings
        bookings = list_bookings(vendor_id)
        filtered = [o for o in bookings if o['order_id'].upper() == order_id]
        if not filtered:
            return f"No order found with ID: {order_id}", []
        response = f"🧾 **Order {order_id} Details:**\n"
        for o in filtered:
            response += f"- {o['product_name']} | Qty: {o['qty']} | Price: ₹{o.get('price', 'N/A')}\n"
        return response, []

    # ═════════════════════════════════════════════════════════════════════════════
    # 12. AI FALLBACK (RAG + OpenAI)
    # ═════════════════════════════════════════════════════════════════════════════
    
    if rag_service:
        docs = rag_service.retrieve_documents(user_message, top_k=4)
        context = rag_service.format_documents_for_context(docs)
    else:
        docs = []
        context = ""

    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + chat_history
    user_content = user_message + ("\n\n" + context if context else "")
    messages.append({"role": "user", "content": user_content})

    try:
        resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            max_tokens=700,
            temperature=0.7,
        )

        text = resp.choices[0].message.content
        return text, docs

    except Exception as e:
        return f"I'm having trouble processing that. Could you rephrase?", docs
