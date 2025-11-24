import streamlit as st
import requests
import json
import os
import re
from typing import List, Dict

# -------------------------
# Configuration
# -------------------------
API = os.environ.get("API_URL", "http://127.0.0.1:8787")
PRODUCTS_FILE = "/mnt/data/varun_products_full.json"

st.set_page_config(page_title="Varun Beverages Chat", layout="centered", initial_sidebar_state="collapsed")

# -------------------------
# Session state
# -------------------------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "vendor_id" not in st.session_state:
    st.session_state.vendor_id = None
if "vendor_email" not in st.session_state:
    st.session_state.vendor_email = None
if "vendor_name" not in st.session_state:
    st.session_state.vendor_name = None
if "products" not in st.session_state:
    st.session_state.products = None
if "show_register_form" not in st.session_state:
    st.session_state.show_register_form = False
if "show_login_form" not in st.session_state:
    st.session_state.show_login_form = False
if "pending_email" not in st.session_state:
    st.session_state.pending_email = None
if "pending_name" not in st.session_state:
    st.session_state.pending_name = None
if "pending_company" not in st.session_state:
    st.session_state.pending_company = None
if "show_otp_form" not in st.session_state:
    st.session_state.show_otp_form = False

# -------------------------
# Styling
# -------------------------
st.markdown("""
<style>
    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    
    .chat-main { max-width: 700px; margin: 0 auto; }
    
    .chat-bubble {
        display: inline-block;
        padding: 12px 16px;
        border-radius: 18px;
        margin: 8px 0;
        max-width: 85%;
        word-wrap: break-word;
        font-size: 14px;
        line-height: 1.5;
    }
    
    .user-msg {
        background-color: #dcf8c6;
        margin-left: auto;
        margin-right: 0;
    }
    
    .bot-msg {
        background-color: #e3f2fd;
        margin-right: auto;
        margin-left: 0;
    }
    
    .messages-container {
        display: flex;
        flex-direction: column;
        gap: 4px;
        margin-bottom: 20px;
        max-height: 400px;
        overflow-y: auto;
        padding: 12px;
        border: 1px solid #eee;
        border-radius: 8px;
        background: #fafafa;
    }
    
    .chat-header {
        text-align: center;
        padding: 20px 0 16px 0;
        border-bottom: 2px solid #eee;
        margin-bottom: 16px;
    }
    
    .status-bar {
        text-align: center;
        padding: 10px;
        margin-bottom: 16px;
        border-radius: 6px;
        font-size: 13px;
        font-weight: 500;
    }
    
    .status-login { background: #d4edda; color: #155724; }
    .status-guest { background: #fff3cd; color: #856404; }
    
    .form-container {
        background: #f8f9fa;
        padding: 24px;
        border-radius: 12px;
        border: 1px solid #dee2e6;
        margin: 16px 0;
    }
    
    .form-title {
        font-size: 18px;
        font-weight: 600;
        margin-bottom: 20px;
        text-align: center;
        color: #212529;
    }
    
    .form-section {
        display: flex;
        flex-direction: column;
        gap: 16px;
    }
    
    .input-group label {
        font-weight: 500;
        font-size: 14px;
        margin-bottom: 6px;
        color: #495057;
    }
    
    .input-group input {
        width: 100%;
        padding: 12px;
        border: 1px solid #ced4da;
        border-radius: 6px;
        font-size: 14px;
    }
    
    .btn-group {
        display: flex;
        gap: 12px;
        margin-top: 20px;
    }
    
    .logout-btn {
        text-align: center;
        margin-top: 16px;
    }
</style>
""", unsafe_allow_html=True)

# -------------------------
# Helpers
# -------------------------
EMAIL_RE = re.compile(r"[^@]+@[^@]+\.[^@]+")

def valid_email(e: str) -> bool:
    return bool(EMAIL_RE.match(e))

def load_products(path=PRODUCTS_FILE) -> List[Dict]:
    """Load products from JSON"""
    try:
        with open(path, "r", encoding="utf-8") as f:
            j = json.load(f)
        out = []
        for cat in j.get("categories", []):
            category = cat.get("category", "Other")
            items = cat.get("items", [])
            for it in items:
                out.append({
                    "name": it.get("name"),
                    "image": it.get("image"),
                    "url": it.get("link") or it.get("url", ""),
                    "category": category
                })
        if out:
            return out
    except Exception as e:
        pass
    
    # Fallback products
    return [
        {"name": "Pepsi", "category": "Beverages", "image": "", "url": ""},
        {"name": "7UP", "category": "Beverages", "image": "", "url": ""},
        {"name": "Mountain Dew", "category": "Beverages", "image": "", "url": ""},
        {"name": "Sting", "category": "Beverages", "image": "", "url": ""},
        {"name": "Mirinda", "category": "Beverages", "image": "", "url": ""},
        {"name": "Aquafina", "category": "Beverages", "image": "", "url": ""},
        {"name": "Lays", "category": "Food", "image": "", "url": ""},
        {"name": "Doritos", "category": "Food", "image": "", "url": ""},
        {"name": "Cheetos", "category": "Food", "image": "", "url": ""},
    ]

def post_chat(message: str, vendor_id=None, chat_history=None):
    payload = {"message": message}
    if vendor_id:
        payload["vendor_id"] = vendor_id
    if chat_history:
        payload["chat_history"] = chat_history
    try:
        r = requests.post(f"{API}/chat", json=payload, timeout=20)
        return r.status_code, r.json()
    except Exception as e:
        return 500, {"response": f"Error: {e}"}

def call_register(name: str, email: str):
    try:
        r = requests.post(f"{API}/vendor/register", json={"name": name, "email": email}, timeout=10)
        return r.status_code, r.json() if r.text else {}
    except Exception as e:
        return 500, {"error": str(e)}

def call_verify(name: str, email: str, code: str):
    try:
        r = requests.post(f"{API}/vendor/verify", json={"name": name, "email": email, "code": code}, timeout=10)
        return r.status_code, r.json() if r.text else {}
    except Exception as e:
        return 500, {"error": str(e)}

def call_login(email: str, vendor_id: str):
    try:
        r = requests.post(f"{API}/vendor/login", json={"email": email, "vendor_id": vendor_id}, timeout=10)
        return r.status_code, r.json() if r.text else {}
    except Exception as e:
        return 500, {"error": str(e)}

# Load products
if st.session_state.products is None:
    st.session_state.products = load_products(PRODUCTS_FILE)

# -------------------------
# Header
# -------------------------
st.markdown('<div class="chat-header">', unsafe_allow_html=True)
st.markdown("# 🥤 Varun Beverages")
st.markdown("### Chat with us!")
st.markdown('</div>', unsafe_allow_html=True)

# Status bar
if st.session_state.vendor_id:
    st.markdown(f"""
    <div class="status-bar status-login">
    ✅ Logged in as <b>{st.session_state.vendor_name}</b> | {st.session_state.vendor_email}
    </div>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <div class="status-bar status-guest">
    👋 Browse mode - Chat to start!
    </div>
    """, unsafe_allow_html=True)

# -------------------------
# Chat Display
# -------------------------
st.markdown('<div class="messages-container">', unsafe_allow_html=True)

if st.session_state.chat_history:
    for msg in st.session_state.chat_history:
        role = msg.get("role")
        content = msg.get("content")
        
        if role == "user":
            st.markdown(f'<div class="chat-bubble user-msg">{content}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-bubble bot-msg">{content}</div>', unsafe_allow_html=True)

st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# Chat Input (Always show)
# -------------------------
with st.form("chat_form", clear_on_submit=True):
    col1, col2 = st.columns([4, 1])
    
    with col1:
        user_input = st.text_input(
            "You:",
            placeholder="Hi",
            label_visibility="collapsed"
        )
    
    with col2:
        submit = st.form_submit_button("Send", use_container_width=True)

# Process chat input
if submit and user_input:
    user_msg = user_input.strip()
    
    # Add to history
    st.session_state.chat_history.append({"role": "user", "content": user_msg})
    
    # Greeting
    if user_msg.lower() in ["hi", "hii", "hello", "hey", "hiya"]:
        response = "Hi! 👋 Welcome to Varun Beverages. How can I assist you?"
        st.session_state.chat_history.append({"role": "assistant", "content": response})
    
    # Show products
    elif any(word in user_msg.lower() for word in ["product", "show", "menu", "list", "beverages", "food"]):
        by_cat = {}
        for p in st.session_state.products:
            cat = p.get("category", "Other")
            by_cat.setdefault(cat, []).append(p)
        
        lines = ["Here are our products:\n"]
        for cat, items in by_cat.items():
            lines.append(f"**{cat}:**")
            for it in items:
                lines.append(f"• {it['name']}")
            lines.append("")
        
        lines.append("Which one would you like to order?")
        response = "\n".join(lines)
        st.session_state.chat_history.append({"role": "assistant", "content": response})
    
    # Order intent
    elif any(word in user_msg.lower() for word in ["order", "want", "need", "buy", "crate", "box"]):
        if not st.session_state.vendor_id:
            response = "To place an order, you need to login first.\n\nAre you a new vendor or existing vendor?"
            st.session_state.chat_history.append({"role": "assistant", "content": response})
            st.session_state.show_login_choice = True
        else:
            status, resp = post_chat(user_msg, vendor_id=st.session_state.vendor_id, chat_history=st.session_state.chat_history)
            response = resp.get("response", "Order placed!")
            st.session_state.chat_history.append({"role": "assistant", "content": response})
    
    else:
        # Send to backend
        status, resp = post_chat(user_msg, vendor_id=st.session_state.vendor_id, chat_history=st.session_state.chat_history)
        response = resp.get("response", "I didn't understand. Please try again.")
        st.session_state.chat_history.append({"role": "assistant", "content": response})
    
    st.rerun()

# -------------------------
# Registration Form
# -------------------------
if st.session_state.show_register_form:
    st.markdown('<div class="form-container">', unsafe_allow_html=True)
    st.markdown('<div class="form-title">🆕 New Vendor Registration</div>', unsafe_allow_html=True)
    
    with st.form("register_form"):
        company_name = st.text_input("Company Name", placeholder="e.g., ABC Beverages")
        vendor_name = st.text_input("Vendor Name", placeholder="e.g., John Doe")
        email = st.text_input("Email ID", placeholder="e.g., john@abc.com")
        
        col1, col2 = st.columns(2)
        with col1:
            submit_reg = st.form_submit_button("Generate OTP", use_container_width=True)
        with col2:
            cancel_reg = st.form_submit_button("Cancel", use_container_width=True)
        
        if submit_reg:
            if not company_name or not vendor_name or not email:
                st.error("❌ Please fill all fields")
            elif not valid_email(email):
                st.error("❌ Invalid email format")
            else:
                status, data = call_register(vendor_name, email)
                
                if status == 200:
                    st.session_state.pending_company = company_name
                    st.session_state.pending_name = vendor_name
                    st.session_state.pending_email = email
                    st.session_state.show_otp_form = True
                    st.session_state.show_register_form = False
                    
                    st.success("✅ OTP sent to your email!")
                    st.info(f"📌 Test OTP (dev): {data.get('otp', '123456')}")
                    st.rerun()
                else:
                    st.error(f"❌ {data.get('error', 'Registration failed')}")
        
        if cancel_reg:
            st.session_state.show_register_form = False
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# OTP Form
# -------------------------
if st.session_state.show_otp_form:
    st.markdown('<div class="form-container">', unsafe_allow_html=True)
    st.markdown('<div class="form-title">🔐 Verify OTP</div>', unsafe_allow_html=True)
    st.info(f"📧 OTP sent to: {st.session_state.pending_email}")
    
    with st.form("otp_form"):
        otp_code = st.text_input("Enter OTP", placeholder="e.g., 123456")
        
        col1, col2 = st.columns(2)
        with col1:
            submit_otp = st.form_submit_button("✅ Verify OTP", use_container_width=True)
        with col2:
            cancel_otp = st.form_submit_button("❌ Cancel", use_container_width=True)
        
        if submit_otp:
            if not otp_code:
                st.error("❌ Please enter OTP")
            else:
                status, data = call_verify(st.session_state.pending_name, st.session_state.pending_email, otp_code)
                
                if status == 200:
                    vendor_id = data.get("vendor_id")
                    st.session_state.vendor_id = vendor_id
                    st.session_state.vendor_email = st.session_state.pending_email
                    st.session_state.vendor_name = st.session_state.pending_name
                    st.session_state.show_otp_form = False
                    
                    # Add to chat
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": f"✅ Account created successfully!\n\nYour Vendor ID: {vendor_id}\n\nYou're now logged in. What would you like to order?"
                    })
                    
                    st.success("✅ Account created! You're logged in.")
                    st.rerun()
                else:
                    st.error(f"❌ Invalid OTP")
        
        if cancel_otp:
            st.session_state.show_otp_form = False
            st.rerun()
    
    # Resend OTP section
    st.markdown("---")
    st.markdown("**Didn't receive OTP?**")
    
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🔄 Resend OTP", use_container_width=True, key="resend_otp_btn"):
            # Call register again to get new OTP
            status, data = call_register(st.session_state.pending_name, st.session_state.pending_email)
            
            if status == 200:
                st.success("✅ OTP resent successfully!")
                st.info(f"📌 New OTP sent to {st.session_state.pending_email}")
            else:
                st.error("❌ Failed to resend OTP. Please try again.")
    
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# Login Form
# -------------------------
if st.session_state.show_login_form:
    st.markdown('<div class="form-container">', unsafe_allow_html=True)
    st.markdown('<div class="form-title">🔑 Existing Vendor Login</div>', unsafe_allow_html=True)
    
    with st.form("login_form"):
        login_email = st.text_input("Email ID", placeholder="e.g., john@abc.com")
        login_vendor_id = st.text_input("Vendor ID", placeholder="e.g., VD1234abcd")
        
        col1, col2 = st.columns(2)
        with col1:
            submit_login = st.form_submit_button("Login", use_container_width=True)
        with col2:
            cancel_login = st.form_submit_button("Cancel", use_container_width=True)
        
        if submit_login:
            if not login_email or not login_vendor_id:
                st.error("❌ Please fill all fields")
            elif not valid_email(login_email):
                st.error("❌ Invalid email format")
            else:
                status, data = call_login(login_email, login_vendor_id)
                
                if status == 200:
                    st.session_state.vendor_id = data.get("vendor_id")
                    st.session_state.vendor_email = login_email
                    st.session_state.vendor_name = data.get("name", "User")
                    st.session_state.show_login_form = False
                    
                    # Add to chat
                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": f"✅ Welcome back, {st.session_state.vendor_name}!\n\nYou're now logged in. What would you like to order?"
                    })
                    
                    st.success("✅ Login successful!")
                    st.rerun()
                else:
                    st.error(f"❌ Login failed: Invalid credentials")
        
        if cancel_login:
            st.session_state.show_login_form = False
            st.rerun()
    
    st.markdown('</div>', unsafe_allow_html=True)

# -------------------------
# Show Login/Register Choice
# -------------------------
if hasattr(st.session_state, 'show_login_choice') and st.session_state.show_login_choice:
    st.markdown("---")
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("🆕 New Vendor", use_container_width=True, key="new_vendor_btn"):
            st.session_state.chat_history.append({"role": "user", "content": "new vendor"})
            st.session_state.show_register_form = True
            st.session_state.show_login_choice = False
            st.rerun()
    
    with col2:
        if st.button("📋 Existing Vendor", use_container_width=True, key="existing_vendor_btn"):
            st.session_state.chat_history.append({"role": "user", "content": "existing vendor"})
            st.session_state.show_login_form = True
            st.session_state.show_login_choice = False
            st.rerun()

# -------------------------
# Logout
# -------------------------
if st.session_state.vendor_id:
    st.markdown('<div class="logout-btn">', unsafe_allow_html=True)
    if st.button("🚪 Logout", use_container_width=True):
        st.session_state.vendor_id = None
        st.session_state.vendor_email = None
        st.session_state.vendor_name = None
        st.session_state.chat_history = []
        st.rerun()
    st.markdown('</div>', unsafe_allow_html=True)

# Footer
st.markdown("---")
st.markdown("<center><small>🥤 Varun Beverages | Chat with us anytime</small></center>", unsafe_allow_html=True)