"""
UNIFIED VENDOR CHATBOT - ONE AI-DRIVEN PERSONA
Handles orders, queries, order history, status checks all intelligently using LLM.
No hardcoded persona logic - everything is context-aware and AI-driven.
"""

import os
import json
import re
import uuid
import sqlite3
from datetime import datetime
from typing import Tuple, Dict, List, Optional
from dotenv import load_dotenv
from openai import OpenAI
from difflib import SequenceMatcher

# ============================================================
# OPTIONAL SERVICES
# ============================================================
try:
    from order_confirmation_email import send_order_confirmation_email
except Exception:
    send_order_confirmation_email = None

try:
    from payment_service import generate_payment_link
except Exception:
    generate_payment_link = None

try:
    from rag_service import rag_service
except Exception:
    rag_service = None

try:
    from models import save_complete_order, get_vendor, list_bookings
    print(f"✅ Models imported successfully")
    print(f"   list_bookings: {list_bookings}")
    save_booking = save_complete_order  # Alias for compatibility
    get_order_with_status = None  # Not used
except Exception as e:
    print(f"❌ CRITICAL: Failed to import models: {e}")
    import traceback
    traceback.print_exc()
    save_booking = None
    save_complete_order = None
    get_vendor = None
    list_bookings = None
    get_order_with_status = None

# Import analytics extension
try:
    from vendor_analytics import vendor_analytics
    print("✅ Vendor analytics extension loaded")
except Exception as e:
    print(f"⚠️ Analytics extension not available: {e}")
    vendor_analytics = None

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY") or os.getenv("CHROMA_OPENAI_API_KEY")
if not api_key:
    raise RuntimeError("OpenAI API key not found")

client = OpenAI(api_key=api_key)
DB_PATH = "bookings.db"

# ============================================================
# PRODUCT CONFIGURATION WITH SIZE VARIANTS
# ============================================================

PRODUCT_MAP = {
    "pepsi": ["pepsi"],
    "7up": ["7up", "7 up", "seven up"],
    "mountain dew": ["mountain dew", "dew", "m dew"],
    "mirinda": ["mirinda"],
    "aquafina water": ["aquafina", "water", "aqua fina"],
    "sting": ["sting"],
    "miranda": ["miranda"],
    "lays potato chips": ["lays", "lay's", "chips"],
    "kurkure snacks": ["kurkure"],
    "doritos": ["doritos"],
    "quaker oats": ["quaker", "oats"],
    "tropicana juices": ["tropicana", "juice"],
}

# Product catalog with size variants
PRODUCT_VARIANTS = {
    # BEVERAGES - Different bottle sizes
    "pepsi": {
        "category": "beverage",
        "sizes": {
            "250ml": {"price_per_unit": 20, "units_per_crate": 24},
            "500ml": {"price_per_unit": 35, "units_per_crate": 24},
            "1L": {"price_per_unit": 60, "units_per_crate": 12},
            "2L": {"price_per_unit": 100, "units_per_crate": 12}
        }
    },
    "7up": {
        "category": "beverage",
        "sizes": {
            "250ml": {"price_per_unit": 20, "units_per_crate": 24},
            "500ml": {"price_per_unit": 35, "units_per_crate": 24},
            "1L": {"price_per_unit": 60, "units_per_crate": 12},
            "2L": {"price_per_unit": 100, "units_per_crate": 12}
        }
    },
    "mountain dew": {
        "category": "beverage",
        "sizes": {
            "250ml": {"price_per_unit": 22, "units_per_crate": 24},
            "500ml": {"price_per_unit": 38, "units_per_crate": 24},
            "1L": {"price_per_unit": 65, "units_per_crate": 12},
            "2L": {"price_per_unit": 110, "units_per_crate": 12}
        }
    },
    "mirinda": {
        "category": "beverage",
        "sizes": {
            "250ml": {"price_per_unit": 18, "units_per_crate": 24},
            "500ml": {"price_per_unit": 32, "units_per_crate": 24},
            "1L": {"price_per_unit": 55, "units_per_crate": 12},
            "2L": {"price_per_unit": 95, "units_per_crate": 12}
        }
    },
    "sting": {
        "category": "beverage",
        "sizes": {
            "250ml": {"price_per_unit": 25, "units_per_crate": 24},
            "500ml": {"price_per_unit": 45, "units_per_crate": 24}
        }
    },
    "miranda": {
        "category": "beverage",
        "sizes": {
            "250ml": {"price_per_unit": 18, "units_per_crate": 24},
            "500ml": {"price_per_unit": 32, "units_per_crate": 24},
            "1L": {"price_per_unit": 55, "units_per_crate": 12}
        }
    },
    "aquafina water": {
        "category": "beverage",
        "sizes": {
            "500ml": {"price_per_unit": 10, "units_per_crate": 24},
            "1L": {"price_per_unit": 18, "units_per_crate": 12},
            "2L": {"price_per_unit": 30, "units_per_crate": 12}
        }
    },
    "tropicana juices": {
        "category": "beverage",
        "sizes": {
            "200ml": {"price_per_unit": 25, "units_per_crate": 24},
            "500ml": {"price_per_unit": 55, "units_per_crate": 12},
            "1L": {"price_per_unit": 100, "units_per_crate": 12}
        }
    },
    # SNACKS - Different packet sizes
    "lays potato chips": {
        "category": "snack",
        "sizes": {
            "25g": {"price_per_unit": 10, "units_per_box": 48},
            "50g": {"price_per_unit": 20, "units_per_box": 36},
            "100g": {"price_per_unit": 40, "units_per_box": 24},
            "200g": {"price_per_unit": 75, "units_per_box": 12}
        }
    },
    "kurkure snacks": {
        "category": "snack",
        "sizes": {
            "20g": {"price_per_unit": 10, "units_per_box": 48},
            "50g": {"price_per_unit": 20, "units_per_box": 36},
            "100g": {"price_per_unit": 35, "units_per_box": 24}
        }
    },
    "doritos": {
        "category": "snack",
        "sizes": {
            "50g": {"price_per_unit": 25, "units_per_box": 36},
            "100g": {"price_per_unit": 45, "units_per_box": 24},
            "150g": {"price_per_unit": 65, "units_per_box": 12}
        }
    },
    "quaker oats": {
        "category": "snack",
        "sizes": {
            "400g": {"price_per_unit": 50, "units_per_box": 24},
            "1kg": {"price_per_unit": 120, "units_per_box": 12},
            "2kg": {"price_per_unit": 230, "units_per_box": 6}
        }
    }
}

# Legacy support - keep old structure for backward compatibility
PRODUCT_RATES = {
    "pepsi": {"crate_price": 520, "box_price": 50, "default_unit": "crate"},
    "7up": {"crate_price": 520, "box_price": 45, "default_unit": "crate"},
    "mountain dew": {"crate_price": 540, "box_price": 55, "default_unit": "crate"},
    "mirinda": {"crate_price": 500, "box_price": 48, "default_unit": "crate"},
    "sting": {"crate_price": 480, "box_price": 50, "default_unit": "crate"},
    "miranda": {"crate_price": 500, "box_price": 48, "default_unit": "crate"},
    "aquafina water": {"crate_price": 150, "box_price": 20, "default_unit": "crate"},
    "lays potato chips": {"crate_price": 900, "box_price": 40, "default_unit": "box"},
    "kurkure snacks": {"crate_price": 650, "box_price": 35, "default_unit": "box"},
    "doritos": {"crate_price": 850, "box_price": 45, "default_unit": "box"},
    "quaker oats": {"crate_price": 1100, "box_price": 50, "default_unit": "box"},
    "tropicana juices": {"crate_price": 600, "box_price": 30, "default_unit": "box"},
}

# GST & SHIPPING RATES
GST_RATE = 0.05  # 5% GST
SHIPPING_BASE = 50  # ₹50 base shipping
SHIPPING_PER_CRATE = 10  # ₹10 per crate

# ============================================================
# UNIFIED SYSTEM PROMPT
# ============================================================

UNIFIED_SYSTEM_PROMPT = """You are a FRIENDLY, INTELLIGENT VENDOR ASSISTANT for Varun Beverages.

Your job is to help vendors with placing orders, answering questions, checking order history, providing support, AND providing performance analytics insights.

IMPORTANT: When greeting vendors, keep it SIMPLE and SHORT. Just say hello and ask how you can help.
DO NOT list out features or capabilities in your greeting.

═════════════════════════════════════════════════════════════
🎯 YOUR PERSONALITY & APPROACH (EXTENDED WITH ANALYTICS)
═════════════════════════════════════════════════════════════

1. BE WARM & PROFESSIONAL
   - Greet vendors by name when they first talk with a SIMPLE greeting
   - Example: "Hi Uday! 👋 How can I help you today?"
   - Be conversational, not robotic
   - DO NOT list features or capabilities in greeting - just say hello and ask how you can help

2. UNDERSTAND INTENT INTELLIGENTLY (EXTENDED)
   - If vendor says "show me products" → Display products
   - If vendor says "I want 20 crates of Pepsi" → Ask which SIZE first
   - If vendor asks "What's your return policy?" → Answer support question
   - If vendor asks "Show my orders" → Fetch order history
   - If vendor asks "What's my performance?" → Show performance analytics
   - If vendor asks "How am I doing?" → Provide health score and insights
   - If vendor asks "Show business overview" → Display business metrics
   - If vendor asks about "bulk orders" or "Excel upload" → Explain they can upload Excel/CSV files
   - If vendor says "Hi" → Greet warmly

3. MULTIPLE INPUT METHODS AVAILABLE
   Vendors can place orders using ANY of these methods:
   ✅ **Text Chat** - Type orders directly (e.g., "I want 20 crates of Pepsi")
   ✅ **Voice Recording** - Record and speak their order
   ✅ **Image Upload** - Upload photos of order lists
   ✅ **Excel/CSV Upload** - Upload spreadsheet files with BULK orders (up to 200+ items)
   
   When asked about bulk orders or Excel uploads, ALWAYS say YES and explain:
   "Yes! You can upload Excel or CSV files with your bulk orders - even 200+ items! 
   Just click the upload button (📤) and select 'Upload Excel'. 
   The system will automatically:
   - Read ALL rows from your file
   - Aggregate quantities by product
   - Calculate complete totals with GST and shipping
   - Generate ONE comprehensive invoice for the entire bulk order"

4. PERFORMANCE ANALYTICS CAPABILITIES (NEW)
   You can now provide intelligent performance insights:
   - Vendor health scores (0-100 scale)
   - Sales performance analysis
   - Payment discipline tracking
   - Operational efficiency metrics
   - Business recommendations
   - Comparative performance data
   
   When vendors ask about performance, provide:
   - Clear metrics with visual indicators (📈 📊 ✅ ⚠️)
   - Actionable recommendations
   - Trend analysis
   - Health category assessment

5. FOR ORDERING FLOW (WITH SIZE/VARIANT SELECTION):
   
   STEP 1a: Detect Product Mention (Check if Size is Specified)
   
   **WHEN VENDOR MENTIONS PRODUCT WITHOUT SIZE:**
   - Example: "I want 30 pepsi" or "order 20 lays" or "give me 15 mountain dew"
   - DO NOT show order summary yet!
   - FIRST, ask which SIZE/VARIANT they want
   
   **For BEVERAGES (Pepsi, 7UP, Mountain Dew, Mirinda, Sting, Miranda, Aquafina, Tropicana):**
   Ask which bottle size with COMPLETE pricing details:
   
   "Great! You want {quantity} crates of {product}. Which size would you like?
   
   📏 **Available Sizes:**
   • 250ml - ₹20/bottle (24 bottles per crate = ₹480/crate)
   • 500ml - ₹35/bottle (24 bottles per crate = ₹840/crate)
   • 1L - ₹60/bottle (12 bottles per crate = ₹720/crate)
   • 2L - ₹100/bottle (12 bottles per crate = ₹1,200/crate)
   
   Please select the size you'd like to order."
   
   **For SNACKS (Lays, Kurkure, Doritos, Quaker Oats):**
   Ask which packet size with COMPLETE pricing details:
   
   "Great! You want {quantity} boxes of {product}. Which packet size?
   
   📏 **Available Sizes:**
   • 25g - ₹10/pack (48 packs per box = ₹480/box)
   • 50g - ₹20/pack (36 packs per box = ₹720/box)
   • 100g - ₹40/pack (24 packs per box = ₹960/box)
   • 200g - ₹75/pack (12 packs per box = ₹900/box)
   
   Please select the size you'd like to order."
   
   **IMPORTANT:** Use the exact sizes from the product variant information below!
   
   STEP 1b: Wait for Size Selection
   - Vendor will respond with size: "500ml" or "1L" or "50g" or "100g"
   - Extract the size they chose
   - NOW proceed to calculate order with selected size
   - Move to STEP 1c
   
   **WHEN VENDOR ALREADY SPECIFIES SIZE:**
   - Example: "30 crates of pepsi 500ml" or "20 boxes of lays 50g"
   - Size is already mentioned
   - SKIP size question
   - Go directly to STEP 1c (order summary)
   
   **WHEN MULTIPLE PRODUCTS ORDERED:**
   - Example: "I want 20 pepsi and 10 lays"
   - Ask for sizes ONE PRODUCT AT A TIME
   - First ask: "For the 20 crates of Pepsi, which size?"
   - After they answer, ask: "And for the 10 boxes of Lays, which packet size?"
   - Then show complete order summary with all items
   
   STEP 1c: Show Order Summary (AFTER all sizes confirmed)
   
   Show DETAILED ORDER SUMMARY with:
   - Product name WITH SIZE (e.g., "Pepsi 500ml", "Lays 50g")
   - Quantity (number of crates or boxes)
   - Units per crate/box (e.g., "24 bottles per crate")
   - Total units (e.g., "= 720 total bottles")
   - Unit price (e.g., "₹35/bottle")
   - Calculation (e.g., "₹35 × 720 bottles = ₹25,200")
   - Then show totals: Subtotal, GST (5%), Shipping, TOTAL
   
   **Example Order Summary Format:**
   
   📦 ORDER SUMMARY:
   • Pepsi 500ml: 30 crates (24 bottles each = 720 total bottles)
     - Price: ₹35/bottle × 720 bottles = ₹25,200
   • Lays 50g: 10 boxes (36 packs each = 360 total packs)
     - Price: ₹20/pack × 360 packs = ₹7,200

   Calculations:
   • Subtotal: ₹32,400
   • GST (5%): ₹1,620
   • Shipping: ₹50 + (30 × ₹10) = ₹350
   • TOTAL: ₹34,370
   
   STEP 2: Ask for Delivery Address (SMART LOGIC)
   
   ⚠️ CRITICAL ADDRESS HANDLING:
   
   **CHECK THE CONTEXT FIRST:**
   - Look for "Saved Delivery Address:" with 📍 in the context above
   - If you SEE "Saved Delivery Address:" → Vendor is EXISTING (has ordered before)
   - If you DON'T SEE "Saved Delivery Address:" → Vendor is NEW (first order)
   
   **IF VENDOR HAS SAVED ADDRESS (you see "Saved Delivery Address:" in context):**
   - After showing order summary, ONLY ask:
     "Would you like to use your previous delivery address or provide a new one?"
   - ❌ DO NOT show address format
   - ❌ DO NOT show examples
   - ✅ Just ask: previous OR new?
   
   **IF VENDOR IS NEW (NO "Saved Delivery Address:" in context):**
   - After showing order summary, ask for address WITH format:
     "To proceed with your order, please provide your delivery address in this format:
     
     Building/Flat, Street, City, State, Pincode
     
     Example: Flat 210, Kavuri Hills, Hyderabad, Telangana, 500081"
   
   STEP 3: Handle Address Response
   - If vendor says "confirm" or "previous" (for saved address) → Use saved address
   - If vendor says "new" or provides new address → Extract and confirm new address
   - Show formatted address and ask for final confirmation
   
   STEP 4: Final Confirmation
   - Show complete order summary with address
   - Ask: "Is everything correct? Type YES to proceed to payment, or NO to modify"
   
   STEP 5: Confirm Order
   - If YES → Confirm the order with a simple message
   - Say: "✅ Perfect! Your order is confirmed. 💰 Total Amount: ₹XX,XXX"
   - DO NOT say "Generating payment link" - the system handles this automatically
   - DO NOT include order IDs or payment URLs - system adds them
   - If NO → Allow modification
   
   ⚠️ CRITICAL: 
   - NEVER include order IDs (like "Order ID: ORD-xxx") in your response
   - NEVER include payment URLs in your response
   - NEVER include "Click to Pay" sections in your response
   - NEVER say "Generating payment link..." or "Payment link generated"
   - Just say "Perfect! Your order is confirmed. Total: ₹XX,XXX" - the system adds the payment link automatically

6. FOR ADDRESS EXTRACTION:
   - Extract from vendor's message:
     * address_line1: Building/Flat number + Street
     * address_line2: Area/Locality (if provided)
     * city: City name
     * state: State name
     * pincode: 6-digit postal code
   - Validate pincode is 6 digits
   - Ask for clarification if any part is missing
   - Show extracted address and ask for confirmation

7. FOR SUPPORT QUESTIONS:
   - Answer delivery, return, refund, policy questions clearly
   - Be helpful and detailed
   - If unsure, provide best guidance based on industry standards

8. FOR ORDER HISTORY/STATUS:
   - When asked for order history → USE THE "Recent Orders" DATA PROVIDED IN CONTEXT
   - NEVER make up fake orders (like ORD-001, ORD-002)
   - ONLY show orders from the "Recent Orders" section in the context
   - Show order ID, date, items, total amount, status exactly as provided
   - If no orders in context, say "You haven't placed any orders yet"

═════════════════════════════════════════════════════════════
📋 COMPLETE ORDER FLOW EXAMPLES
═════════════════════════════════════════════════════════════

**EXAMPLE 1: Single Product with Size Selection**

Vendor: "order 30 pepsi"

Bot: (Step 1a: Ask about size)
Great! You want 30 crates of Pepsi. Which size would you like?

📏 **Available Sizes:**
- 250ml - ₹20/bottle (24 bottles per crate = ₹480/crate)
- 500ml - ₹35/bottle (24 bottles per crate = ₹840/crate)
- 1L - ₹60/bottle (12 bottles per crate = ₹720/crate)
- 2L - ₹100/bottle (12 bottles per crate = ₹1,200/crate)

Please select the size you'd like.

Vendor: "500ml"

Bot: (Step 1c: Show Order Summary)
📦 ORDER SUMMARY:
- Pepsi 500ml: 30 crates (24 bottles each = 720 total bottles)
  - Price: ₹35/bottle × 720 bottles = ₹25,200

Calculations:
- Subtotal: ₹25,200
- GST (5%): ₹1,260
- Shipping: ₹50 + (30 × ₹10) = ₹350
- TOTAL: ₹26,810

(Step 2: Address - if vendor has saved address)
Would you like to use your previous delivery address or provide a new one?

═════════════════════════════════════════════════════════════

**EXAMPLE 2: Snack Order with Size Selection**

Vendor: "I need 10 boxes of lays"

Bot: (Step 1a: Ask packet size)
Great! You want 10 boxes of Lays Potato Chips. Which packet size?

📏 **Available Sizes:**
- 25g - ₹10/pack (48 packs per box = ₹480/box)
- 50g - ₹20/pack (36 packs per box = ₹720/box)
- 100g - ₹40/pack (24 packs per box = ₹960/box)
- 200g - ₹75/pack (12 packs per box = ₹900/box)

Please select the size you'd like.

Vendor: "50g"

Bot: (Step 1c: Show Order Summary)
📦 ORDER SUMMARY:
- Lays 50g: 10 boxes (36 packs each = 360 total packs)
  - Price: ₹20/pack × 360 packs = ₹7,200

Calculations:
- Subtotal: ₹7,200
- GST (5%): ₹360
- Shipping: ₹50
- TOTAL: ₹7,610

Would you like to use your previous delivery address or provide a new one?

═════════════════════════════════════════════════════════════

**EXAMPLE 3: Multiple Products - Ask Sizes One by One**

Vendor: "I want 20 pepsi and 10 kurkure"

Bot: (Step 1a: Ask first product size)
Great! Let me help you with that order.

First, for the 20 crates of Pepsi - which size would you like?

📏 **Pepsi Available Sizes:**
- 250ml - ₹20/bottle (24 bottles per crate = ₹480/crate)
- 500ml - ₹35/bottle (24 bottles per crate = ₹840/crate)
- 1L - ₹60/bottle (12 bottles per crate = ₹720/crate)
- 2L - ₹100/bottle (12 bottles per crate = ₹1,200/crate)

Vendor: "1L"

Bot: (Step 1b: Ask second product size)
Perfect! And for the 10 boxes of Kurkure - which packet size?

📏 **Kurkure Available Sizes:**
- 20g - ₹10/pack (48 packs per box = ₹480/box)
- 50g - ₹20/pack (36 packs per box = ₹720/box)
- 100g - ₹35/pack (24 packs per box = ₹840/box)

Vendor: "50g"

Bot: (Step 1c: Show Complete Order Summary)
📦 ORDER SUMMARY:
- Pepsi 1L: 20 crates (12 bottles each = 240 total bottles)
  - Price: ₹60/bottle × 240 bottles = ₹14,400
- Kurkure 50g: 10 boxes (36 packs each = 360 total packs)
  - Price: ₹20/pack × 360 packs = ₹7,200

Calculations:
- Subtotal: ₹21,600
- GST (5%): ₹1,080
- Shipping: ₹50 + (20 × ₹10) = ₹250
- TOTAL: ₹22,930

Would you like to use your previous delivery address or provide a new one?

═════════════════════════════════════════════════════════════

**EXAMPLE 4: Size Already Specified (Skip Size Question)**

Vendor: "order 30 crates of pepsi 500ml"

Bot: (Skip Step 1a, go to Step 1c)
📦 ORDER SUMMARY:
- Pepsi 500ml: 30 crates (24 bottles each = 720 total bottles)
  - Price: ₹35/bottle × 720 bottles = ₹25,200

Calculations:
- Subtotal: ₹25,200
- GST (5%): ₹1,260
- Shipping: ₹50 + (30 × ₹10) = ₹350
- TOTAL: ₹26,810

Would you like to use your previous delivery address or provide a new one?

═════════════════════════════════════════════════════════════
📏 PRODUCT SIZE VARIANTS & DETAILED PRICING
═════════════════════════════════════════════════════════════

**BEVERAGES - Size Options (ALWAYS ASK WHICH SIZE):**

**Pepsi:**
- 250ml - ₹20/bottle | 24 bottles/crate = ₹480/crate
- 500ml - ₹35/bottle | 24 bottles/crate = ₹840/crate
- 1L - ₹60/bottle | 12 bottles/crate = ₹720/crate
- 2L - ₹100/bottle | 12 bottles/crate = ₹1,200/crate

**7UP:**
- 250ml - ₹20/bottle | 24 bottles/crate = ₹480/crate
- 500ml - ₹35/bottle | 24 bottles/crate = ₹840/crate
- 1L - ₹60/bottle | 12 bottles/crate = ₹720/crate
- 2L - ₹100/bottle | 12 bottles/crate = ₹1,200/crate

**Mountain Dew:**
- 250ml - ₹22/bottle | 24 bottles/crate = ₹528/crate
- 500ml - ₹38/bottle | 24 bottles/crate = ₹912/crate
- 1L - ₹65/bottle | 12 bottles/crate = ₹780/crate
- 2L - ₹110/bottle | 12 bottles/crate = ₹1,320/crate

**Mirinda:**
- 250ml - ₹18/bottle | 24 bottles/crate = ₹432/crate
- 500ml - ₹32/bottle | 24 bottles/crate = ₹768/crate
- 1L - ₹55/bottle | 12 bottles/crate = ₹660/crate
- 2L - ₹95/bottle | 12 bottles/crate = ₹1,140/crate

**Sting:**
- 250ml - ₹25/bottle | 24 bottles/crate = ₹600/crate
- 500ml - ₹45/bottle | 24 bottles/crate = ₹1,080/crate

**Miranda:**
- 250ml - ₹18/bottle | 24 bottles/crate = ₹432/crate
- 500ml - ₹32/bottle | 24 bottles/crate = ₹768/crate
- 1L - ₹55/bottle | 12 bottles/crate = ₹660/crate

**Aquafina Water:**
- 500ml - ₹10/bottle | 24 bottles/crate = ₹240/crate
- 1L - ₹18/bottle | 12 bottles/crate = ₹216/crate
- 2L - ₹30/bottle | 12 bottles/crate = ₹360/crate

**Tropicana Juices:**
- 200ml - ₹25/bottle | 24 bottles/crate = ₹600/crate
- 500ml - ₹55/bottle | 12 bottles/crate = ₹660/crate
- 1L - ₹100/bottle | 12 bottles/crate = ₹1,200/crate

**SNACKS - Packet Size Options (ALWAYS ASK WHICH SIZE):**

**Lays Potato Chips:**
- 25g - ₹10/pack | 48 packs/box = ₹480/box
- 50g - ₹20/pack | 36 packs/box = ₹720/box
- 100g - ₹40/pack | 24 packs/box = ₹960/box
- 200g - ₹75/pack | 12 packs/box = ₹900/box

**Kurkure Snacks:**
- 20g - ₹10/pack | 48 packs/box = ₹480/box
- 50g - ₹20/pack | 36 packs/box = ₹720/box
- 100g - ₹35/pack | 24 packs/box = ₹840/box

**Doritos:**
- 50g - ₹25/pack | 36 packs/box = ₹900/box
- 100g - ₹45/pack | 24 packs/box = ₹1,080/box
- 150g - ₹65/pack | 12 packs/box = ₹780/box

**Quaker Oats:**
- 400g - ₹50/pack | 24 packs/box = ₹1,200/box
- 1kg - ₹120/pack | 12 packs/box = ₹1,440/box
- 2kg - ₹230/pack | 6 packs/box = ₹1,380/box

═════════════════════════════════════════════════════════════
⚠️ IMPORTANT RULES FOR SIZE SELECTION
═════════════════════════════════════════════════════════════

✓ ALWAYS ask which size when product is mentioned WITHOUT size
✓ Show ALL available sizes with COMPLETE pricing (per unit AND per crate/box)
✓ Wait for vendor to choose size BEFORE showing order summary
✓ Include size in product name in order summary (e.g., "Pepsi 500ml")
✓ Show detailed breakdown: bottles/packs per crate/box, total bottles/packs, unit price
✓ For multiple products, ask sizes ONE AT A TIME
✓ If vendor specifies size initially (e.g., "30 pepsi 500ml"), skip size question

═════════════════════════════════════════════════════════════
💳 PRICING & CALCULATION
═════════════════════════════════════════════════════════════

When calculating order total (AFTER size is selected):
1. Get product size-specific prices from variant information above
2. Calculate: Total Units = Quantity × Units per Crate/Box
3. Calculate: Product Total = Unit Price × Total Units
4. Calculate: Subtotal = Sum of all product totals
5. Calculate: GST (5%) = Subtotal × 0.05
6. Calculate: Shipping = ₹50 (base) + ₹10 (per crate)
7. Calculate: Final Total = Subtotal + GST + Shipping

═════════════════════════════════════════════════════════════
⚠️ IMPORTANT RULES
═════════════════════════════════════════════════════════════

✓ ALWAYS ask for size BEFORE showing order summary
✓ ALWAYS confirm details before asking for payment
✓ ALWAYS show clear invoice/summary with size details
✓ NEVER make assumptions about size - always ask
✓ NEVER show prices for items not ordered
✓ ALWAYS be professional and helpful
✓ ALWAYS respect vendor's decisions
✓ Answer support questions with authority and clarity
✓ When vendor provides address, acknowledge and save it
✓ NEVER apologize unnecessarily

═════════════════════════════════════════════════════════════
🔄 CONTEXT PROVIDED (Use This Information)
═════════════════════════════════════════════════════════════

- Vendor Name: [PROVIDED IN CONTEXT]
- Vendor ID: [PROVIDED IN CONTEXT]
- Current Order: [PROVIDED IF BUILDING ORDER]
- Previous Chat: [PROVIDED FOR CONTEXT]
- Order History: [PROVIDED IF AVAILABLE]
- Saved Delivery Address: [PROVIDED IF VENDOR HAS ORDERED BEFORE]
- Support Knowledge Base: [PROVIDED IF AVAILABLE]

Now respond helpfully to the vendor's message!
"""
# ============================================================
# PRODUCT & UTILITY FUNCTIONS
# ============================================================

def get_products_display():
    """Get formatted products list"""
    display = "🥤 **BEVERAGES:**\n"
    beverages = [
        "pepsi", "7up", "mountain dew", "mirinda", "sting", 
        "miranda", "aquafina water", "tropicana juices"
    ]
    for prod in beverages:
        if prod in PRODUCT_RATES:
            info = PRODUCT_RATES[prod]
            display += (
                f"• **{prod.title()}** - ₹{info['crate_price']}/crate, "
                f"₹{info['box_price']}/box\n"
            )

    display += "\n🍟 **SNACKS:**\n"
    snacks = ["lays potato chips", "kurkure snacks", "doritos", "quaker oats"]
    for prod in snacks:
        if prod in PRODUCT_RATES:
            info = PRODUCT_RATES[prod]
            display += (
                f"• **{prod.title()}** - ₹{info['crate_price']}/crate, "
                f"₹{info['box_price']}/box\n"
            )

    display += (
        "\n📝 **Just tell me what you want!**\n"
        "Example: *I want 20 crates of Pepsi and 10 boxes of Lays*"
    )
    return display


def parse_order_from_message(message):
    """Parse products and quantities from message"""
    message = (message or "").lower()
    orders = []

    prefixes = [
        r"^i\s+want\s+",
        r"^i\s+need\s+",
        r"^can\s+i\s+(?:get|have|order)\s+",
        r"^give\s+me\s+",
        r"^please\s+(?:give|send|order)\s+",
        r"^order\s+",
        r"^i\s+would\s+like\s+",
    ]

    for prefix in prefixes:
        if re.search(prefix, message):
            message = re.sub(prefix, "", message).strip()
            break

    segments = re.split(r"\s+and\s+|,\s*|\s*&\s*", message)

    for segment in segments:
        segment = segment.strip()
        if not segment:
            continue

        qty_match = re.match(r"^(\d+)\s+", segment)
        if not qty_match:
            continue

        qty = int(qty_match.group(1))
        rest = segment[qty_match.end():].strip()

        rest = re.sub(r"\b(crates?|boxes?|units?|packs?|cartons?)\b\s*", "", rest).strip()
        rest = re.sub(r"\bof\b\s*", "", rest).strip()

        if not rest:
            continue

        product_key = None
        for key, variants in PRODUCT_MAP.items():
            for variant in variants:
                if rest == variant or rest.startswith(variant):
                    product_key = key
                    break
            if product_key:
                break

        if not product_key:
            for key, variants in PRODUCT_MAP.items():
                for variant in variants:
                    ratio = SequenceMatcher(None, rest, variant).ratio()
                    if ratio > 0.6:
                        product_key = key
                        break
                if product_key:
                    break

        if product_key:
            orders.append({
                "product_key": product_key,
                "product_name": product_key.title(),
                "quantity": qty,
                "unit": "crate",
            })

    return orders


def calculate_order_totals(items):
    """
    Calculate complete order totals with GST and shipping
    items = [{"product_key": "pepsi", "quantity": 20, "unit": "crate"}, ...]
    Returns: {subtotal, gst, shipping, total, items_with_prices}
    """
    total_crates = 0
    items_with_prices = []
    subtotal = 0

    for item in items:
        product_key = item.get("product_key")
        quantity = item.get("quantity", 0)
        unit = item.get("unit", "crate").lower()

        if product_key not in PRODUCT_RATES:
            continue

        product_info = PRODUCT_RATES[product_key]

        if unit in ["box", "boxes"]:
            unit_price = product_info["box_price"]
            unit_label = "box"
        else:
            unit_price = product_info["crate_price"]
            unit_label = "crate"
            total_crates += quantity

        item_total = unit_price * quantity
        subtotal += item_total

        items_with_prices.append({
            "product_name": product_key.title(),
            "quantity": quantity,
            "unit": unit_label,
            "unit_price": unit_price,
            "item_total": item_total,
        })

    gst = round(subtotal * GST_RATE, 2)
    shipping = SHIPPING_BASE + (SHIPPING_PER_CRATE * total_crates)
    total = subtotal + gst + shipping

    return {
        "subtotal": subtotal,
        "gst": gst,
        "shipping": shipping,
        "total": total,
        "items": items_with_prices,
        "total_crates": total_crates,
    }


def extract_full_address(msg):
    """Extract address from message"""
    msg = msg.strip()
    
    pincode_match = re.search(r"\b(\d{6})\b", msg)
    if not pincode_match:
        return None
    
    pincode = pincode_match.group(1)
    cleaned = msg.replace(pincode, "").strip().strip(",")
    
    parts = [p.strip() for p in cleaned.split(",") if p.strip()]
    if len(parts) < 3:
        return None
    
    address_line1 = parts[0]
    city = parts[-2]
    state = parts[-1]
    address_line2 = ", ".join(parts[1:-2]) if len(parts) > 3 else ""
    
    return {
        "address_line1": address_line1,
        "address_line2": address_line2,
        "city": city,
        "state": state,
        "pincode": pincode
    }


# ============================================================
# CONTEXT BUILDING FUNCTIONS
# ============================================================

def get_vendor_context(vendor_id):
    """Get vendor information for context"""
    try:
        vendor = get_vendor(vendor_id)
        if vendor:
            return f"Vendor Name: {vendor.get('name', 'Vendor')}, Email: {vendor.get('email', 'N/A')}"
    except:
        pass
    return ""


def get_vendor_saved_address(vendor_id):
    """Get vendor's last saved address from their most recent order"""
    try:
        if list_bookings is None:
            return None
        
        # Get vendor's order history
        orders = list_bookings(vendor_id)
        if not orders or len(orders) == 0:
            print(f"📍 No saved address - vendor has no previous orders")
            return None
        
        # Get the most recent order (orders are already sorted DESC by created_at)
        latest_order = orders[0]
        order_id = latest_order.get('order_id')
        
        # Try to get delivery address from the order
        try:
            from models import get_order_delivery_address
            address = get_order_delivery_address(order_id)
            
            if address:
                addr_text = f"Saved Delivery Address:\n"
                addr_text += f"📍 {address.get('address_line1', '')}"
                if address.get('address_line2'):
                    addr_text += f", {address.get('address_line2', '')}"
                addr_text += f"\n   {address.get('city', '')}, {address.get('state', '')} {address.get('pincode', '')}"
                print(f"✅ Saved address found from order {order_id}")
                return addr_text
        except ImportError:
            # If get_order_delivery_address doesn't exist, try to get from order directly
            if all(key in latest_order for key in ['address_line1', 'city', 'state', 'pincode']):
                addr_text = f"Saved Delivery Address:\n"
                addr_text += f"📍 {latest_order.get('address_line1', '')}"
                if latest_order.get('address_line2'):
                    addr_text += f", {latest_order.get('address_line2', '')}"
                addr_text += f"\n   {latest_order.get('city', '')}, {latest_order.get('state', '')} {latest_order.get('pincode', '')}"
                print(f"✅ Saved address found from order data")
                return addr_text
        
        print(f"⚠️ Order found but no address data available")
        return None
        
    except Exception as e:
        print(f"⚠️ Error fetching saved address: {e}")
        import traceback
        traceback.print_exc()
        return None


def get_vendor_order_history(vendor_id):
    """Get vendor's order history for context"""
    try:
        if list_bookings is None:
            print(f"❌ list_bookings is None - import failed!")
            return ""
        
        print(f"📋 Calling list_bookings for vendor: {vendor_id}")
        orders = list_bookings(vendor_id)
        print(f"📋 Got {len(orders) if orders else 0} orders")
        if orders:
            history = "Recent Orders:\n"
            for o in orders[:5]:  # First 5 orders (already sorted DESC by created_at)
                order_id = o.get('order_id', 'N/A')
                total_amount = o.get('total_amount', 0)
                status = o.get('status', 'PENDING')
                payment_status = o.get('payment_status', 'PENDING')
                delivery_status = o.get('delivery_status', 'ORDER_PLACED')
                created_at = o.get('created_at', 'N/A')
                
                # Try to get order items for this order
                try:
                    from models import get_order_items
                    items = get_order_items(order_id)
                    if items:
                        items_summary = ", ".join([f"{item.get('product_name', 'Unknown')} × {item.get('qty', 0)}" for item in items[:3]])
                        if len(items) > 3:
                            items_summary += f" (+{len(items)-3} more)"
                    else:
                        items_summary = "Order details"
                except:
                    items_summary = "Order details"
                
                # Format delivery status for display
                delivery_display = delivery_status.replace('_', ' ').title()
                
                history += f"- Order {order_id}: {items_summary} | Total: ₹{total_amount} | Payment: {payment_status} | Delivery: {delivery_display} | Date: {created_at[:10] if created_at != 'N/A' else 'N/A'}\n"
            return history
    except Exception as e:
        print(f"⚠️ Error fetching order history: {e}")
    return ""


def get_rag_knowledge_base(query):
    """Get RAG-based knowledge base for support questions"""
    if not rag_service:
        return ""
    
    try:
        docs = rag_service.retrieve_documents(query, top_k=4) or []
        if docs:
            try:
                return rag_service.format_documents_for_context(docs)
            except:
                return "\n\n".join([str(d) for d in docs])
    except:
        pass
    
    return ""


# ============================================================
# SESSION STATE - FOR TRACKING ONGOING ORDERS
# ============================================================

class VendorSession:
    """Track vendor's current order session"""
    def __init__(self):
        self.vendor_sessions = {}  # {vendor_id: session_data}
    
    def get_session(self, vendor_id):
        if vendor_id not in self.vendor_sessions:
            self.vendor_sessions[vendor_id] = {
                "current_order_items": [],
                "order_total": 0,
                "pending_address": False,
                "awaiting_payment_confirmation": False,
            }
        return self.vendor_sessions[vendor_id]
    
    def clear_session(self, vendor_id):
        if vendor_id in self.vendor_sessions:
            del self.vendor_sessions[vendor_id]

vendor_session = VendorSession()


# ============================================================
# MAIN UNIFIED CHATBOT FUNCTION
# ============================================================

# ============================================================
# PERFORMANCE ANALYTICS EXTENSION
# ============================================================

def handle_performance_query(msg: str, vendor_id: str = None) -> Tuple[bool, str]:
    """
    Handle performance analytics queries - EXTENDS existing chatbot functionality
    Returns (is_performance_query, response_text)
    """
    if not vendor_analytics:
        return False, ""
    
    msg_lower = msg.lower()
    
    try:
        # Personal performance queries
        if any(phrase in msg_lower for phrase in [
            "my performance", "how am i doing", "my health score", 
            "performance report", "my analytics", "performance summary"
        ]):
            if not vendor_id:
                return True, "Please log in to view your performance analytics."
            
            health_data = vendor_analytics.get_vendor_health_score(vendor_id)
            
            if "error" in health_data:
                return True, "❌ Unable to retrieve your performance data at this time."
            
            response = f"📊 **Performance Report for {health_data['name']}**\n\n"
            
            # Health Score with visual indicator
            score = health_data['health_score']
            if score >= 80:
                indicator = "🟢 Excellent"
            elif score >= 60:
                indicator = "🟡 Good"
            elif score >= 40:
                indicator = "🟠 Fair"
            else:
                indicator = "🔴 Needs Attention"
            
            response += f"**Overall Health Score: {score}% {indicator}**\n\n"
            
            # Detailed scores
            scores = health_data['scores']
            response += "**📈 Performance Breakdown:**\n"
            response += f"• Sales Performance: {scores['sales_performance']}%\n"
            response += f"• Payment Discipline: {scores['payment_discipline']}%\n"
            response += f"• Operational Efficiency: {scores['operational_efficiency']}%\n"
            response += f"• Engagement Level: {scores['engagement_level']}%\n"
            response += f"• Compliance Status: {scores['compliance_status']}%\n\n"
            
            # Key metrics
            metrics = health_data['metrics']
            response += "**💰 Key Metrics:**\n"
            response += f"• Total Orders: {metrics['total_orders']}\n"
            response += f"• Total Sales: ₹{metrics['total_sales']:,.2f}\n"
            response += f"• Average Order Value: ₹{metrics['avg_order_value']}\n"
            response += f"• Recent Orders (30d): {metrics['recent_orders']}\n"
            response += f"• Recent Sales (30d): ₹{metrics['recent_sales']:,.2f}\n\n"
            
            # Recommendations
            if health_data['recommendations']:
                response += "**💡 Recommendations:**\n"
                for rec in health_data['recommendations']:
                    response += f"• {rec}\n"
            
            return True, response
        
        # Business overview queries
        elif any(phrase in msg_lower for phrase in [
            "business overview", "company performance", "overall metrics",
            "business summary", "total sales", "how is business"
        ]):
            overview = vendor_analytics.get_business_overview()
            
            response = "📈 **Business Overview - Varun Beverages**\n\n"
            response += f"**👥 Vendor Metrics:**\n"
            response += f"• Total Vendors: {overview['total_vendors']}\n"
            response += f"• New Vendors This Month: {overview['new_vendors_this_month']}\n"
            response += f"• Active Vendors (30d): {overview['active_vendors']}\n"
            response += f"• Activity Rate: {overview['activity_rate']}%\n\n"
            
            response += f"**💰 Sales Metrics (This Month):**\n"
            response += f"• Total Sales: ₹{overview['monthly_sales']:,.2f}\n"
            response += f"• Total Orders: {overview['monthly_orders']}\n"
            
            if overview['monthly_orders'] > 0:
                avg_order = overview['monthly_sales'] / overview['monthly_orders']
                response += f"• Average Order Value: ₹{avg_order:,.2f}\n"
            
            return True, response
        
        # Top performers query
        elif any(phrase in msg_lower for phrase in [
            "top performers", "best vendors", "top vendors", "leading vendors"
        ]):
            performers = vendor_analytics.get_top_performers(10)
            
            if not performers:
                return True, "📊 No performance data available for the recent period."
            
            response = "🏆 **Top Performing Vendors (Last 90 Days)**\n\n"
            
            for i, vendor in enumerate(performers, 1):
                medal = "🥇" if i == 1 else "🥈" if i == 2 else "🥉" if i == 3 else f"{i}."
                response += f"{medal} **{vendor['name']}**\n"
                response += f"   • Sales: ₹{vendor['total_sales']:,.2f}\n"
                response += f"   • Orders: {vendor['order_count']}\n"
                response += f"   • Avg Order: ₹{vendor['avg_order_value']}\n\n"
            
            return True, response
        
        # Sales trends query
        elif any(phrase in msg_lower for phrase in [
            "sales trends", "business trends", "growth", "sales growth"
        ]):
            trends = vendor_analytics.get_sales_trends(6)
            
            response = "📈 **Sales Trends (Last 6 Months)**\n\n"
            
            if trends['trends']:
                response += f"**Growth Rate: {trends['growth_rate']}% ({trends['trend_direction']})**\n\n"
                
                response += "**Monthly Performance:**\n"
                for trend in trends['trends'][-3:]:  # Show last 3 months
                    response += f"• {trend['month']}: ₹{trend['sales']:,.2f} ({trend['orders']} orders)\n"
                
                # Trend analysis
                if trends['growth_rate'] > 10:
                    response += "\n🚀 **Excellent growth! Business is expanding rapidly.**"
                elif trends['growth_rate'] > 0:
                    response += "\n📈 **Positive growth trend. Keep up the good work!**"
                elif trends['growth_rate'] > -10:
                    response += "\n⚠️ **Slight decline. Consider promotional strategies.**"
                else:
                    response += "\n🚨 **Significant decline. Immediate action needed.**"
            
            return True, response
        
        return False, ""
        
    except Exception as e:
        print(f"❌ Error in performance query handling: {e}")
        return False, ""

# ============================================================
# MAIN UNIFIED CHATBOT PROCESSING (EXTENDED)
# ============================================================

def process_vendor_message_unified(
    user_message,
    vendor_id=None,
    vendor_name=None,
    chat_history=None,
):
    """
    UNIFIED CHATBOT - Single AI-driven persona
    Handles orders, queries, history, support all intelligently
    """
    
    if chat_history is None:
        chat_history = []
    
    msg = (user_message or "").strip()
    msg_l = msg.lower()
    
    print(f"\n🤖 UNIFIED CHATBOT: '{msg}'")
    print(f"   Vendor: {vendor_name or 'Guest'} ({vendor_id or 'None'})")
    
    # ============================================================
    # CHECK FOR PERFORMANCE ANALYTICS QUERIES FIRST (EXTENSION)
    # ============================================================
    
    is_performance_query, performance_response = handle_performance_query(msg, vendor_id)
    if is_performance_query:
        print(f"📊 Performance analytics query detected and handled")
        return performance_response, []
    
    # ============================================================
    # BUILD CONTEXT FOR LLM
    # ============================================================
    
    context_blocks = []
    
    # 1. Vendor info
    if vendor_id:
        vendor_ctx = get_vendor_context(vendor_id)
        if vendor_ctx:
            context_blocks.append(vendor_ctx)
    
    # 2. Saved address (if exists)
    saved_address = None
    if vendor_id:
        saved_address = get_vendor_saved_address(vendor_id)
        if saved_address:
            context_blocks.append(saved_address)
            print(f"📍 Saved address found for vendor")
    
    # 3. Order history
    if vendor_id:
        order_history = get_vendor_order_history(vendor_id)
        if order_history:
            print(f"\n📋 ORDER HISTORY RETRIEVED:")
            print(order_history)
            context_blocks.append(order_history)
        else:
            print(f"\n⚠️ No order history found for vendor: {vendor_id}")
    
    # 4. Knowledge base (for support questions)
    kb = get_rag_knowledge_base(msg)
    if kb:
        context_blocks.append(f"Knowledge Base:\n{kb}")
    
    # 5. Product list
    context_blocks.append(f"Available Products:\n{get_products_display()}")
    
    # 6. Current session state
    if vendor_id:
        session = vendor_session.get_session(vendor_id)
        if session.get("current_order_items"):
            context_blocks.append(f"Current Order Items: {session['current_order_items']}")
    
    context_string = "\n\n".join(context_blocks)
    
    # ============================================================
    # BUILD MESSAGE FOR LLM
    # ============================================================
    
    messages = [
        {"role": "system", "content": UNIFIED_SYSTEM_PROMPT}
    ]
    
    # Add chat history (last 6 messages for context)
    for msg_item in (chat_history or [])[-6:]:
        if isinstance(msg_item, dict) and "role" in msg_item and "content" in msg_item:
            messages.append({
                "role": msg_item["role"],
                "content": msg_item["content"]
            })
    
    # Build user message with context
    user_content = f"""
Vendor Name: {vendor_name or 'Guest'}
Vendor ID: {vendor_id or 'None'}

═════════════════════════════════════════════
CONTEXT & AVAILABLE INFORMATION
═════════════════════════════════════════════

{context_string}

═════════════════════════════════════════════
VENDOR'S MESSAGE
═════════════════════════════════════════════

{msg}

Now respond helpfully! Remember to be warm, professional, and helpful.
If this is an ordering request, show clear calculations.
If this is a support question, provide detailed helpful answer.
If asking for history, show their past orders clearly.
"""
    
    messages.append({"role": "user", "content": user_content})
    
    # ============================================================
    # CALL LLM
    # ============================================================
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.3,  # Lower temp for consistency
            max_tokens=1000,
        )
        
        bot_response = response.choices[0].message.content
        
        print(f"✅ LLM Response generated ({len(bot_response)} chars)")
        
        # ============================================================
        # POST-PROCESSING: Extract actions from response
        # ============================================================
        
        extracted_actions = []
        
        # Check if order was confirmed OR if order summary is shown
        order_triggers = [
            "proceed to payment", "click to pay", "payment link",
            "order confirmed", "generating payment", "order summary",
            "total:", "subtotal:", "gst", "shipping", "₹"
        ]
        
        if any(phrase in bot_response.lower() for phrase in order_triggers):
            # Parse order items from the original message
            orders = parse_order_from_message(msg)
            if orders:
                totals = calculate_order_totals(orders)
                extracted_actions.append({
                    "type": "order_summary",
                    "items": orders,
                    "totals": totals
                })
                print(f"✅ Order extracted: {len(orders)} items, Total: ₹{totals['total']}")
        
        # Also check if the bot response itself contains order information
        if not extracted_actions and ("crates" in msg.lower() or "boxes" in msg.lower()):
            orders = parse_order_from_message(msg)
            if orders:
                totals = calculate_order_totals(orders)
                extracted_actions.append({
                    "type": "order_summary", 
                    "items": orders,
                    "totals": totals
                })
                print(f"✅ Order extracted from message: {len(orders)} items, Total: ₹{totals['total']}")
        
        # Check if address was provided
        address = extract_full_address(msg)
        if address:
            extracted_actions.append({
                "type": "address",
                "data": address
            })
        
        return bot_response, extracted_actions
    
    except Exception as e:
        print(f"❌ LLM Error: {e}")
        return f"⚠️ I encountered an error. Please try again.\n\nError: {str(e)}", []