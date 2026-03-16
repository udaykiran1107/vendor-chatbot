import streamlit as st
import requests
import os
import re

# Handle payment success
query_params = st.query_params
if query_params.get('payment') == 'success':
    st.session_state['vendor_id'] = query_params.get('vendor_id')
    st.success("✅ Payment Successful!")

# ------------------------- 
# Page Configuration
# -------------------------
st.set_page_config(
    page_title="Varun Beverages - Vendor Chat",
    page_icon="🥤",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -------------------------
# Configuration
# -------------------------
BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8787")

# -------------------------
# Session State
# -------------------------
if "vendor_id" not in st.session_state:
    st.session_state.vendor_id = None
if "vendor_email" not in st.session_state:
    st.session_state.vendor_email = None
if "vendor_name" not in st.session_state:
    st.session_state.vendor_name = None

# UNIFIED CHAT HISTORY (single for all messages)
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# Forms & Auth
if "show_register_form" not in st.session_state:
    st.session_state.show_register_form = False
if "show_login_form" not in st.session_state:
    st.session_state.show_login_form = False
if "show_login_choice" not in st.session_state:
    st.session_state.show_login_choice = False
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
st.markdown(
    """
<style>
    .block-container {
        padding-top: 0;
        padding-bottom: 2rem;
        max-width: 1000px;
    }

    #MainMenu { visibility: hidden; }
    footer { visibility: hidden; }
    header { visibility: hidden; }

    /* Header */
    .header-container {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 30px 20px;
        text-align: center;
        box-shadow: 0 4px 20px rgba(102, 126, 234, 0.3);
        margin-bottom: 10px;
        border-radius: 8px;
    }

    .header-container h1 {
        margin: 0;
        font-size: 36px;
        font-weight: 800;
    }

    .header-container p {
        margin: 8px 0 0 0;
        font-size: 14px;
        opacity: 0.9;
    }

    /* Chat Box */
    .chat-box {
        background: #f8fafc;
        border: 2px solid #e2e8f0;
        border-radius: 12px;
        min-height: 200px;
        max-height: 550px;
        overflow-y: auto;
        padding: 14px;
        margin-bottom: 14px;
    }

    .chat-message {
        margin-bottom: 10px;
        display: flex;
        animation: slideIn 0.3s ease;
    }

    @keyframes slideIn {
        from { opacity: 0; transform: translateY(5px); }
        to { opacity: 1; transform: translateY(0); }
    }

    .message-user {
        justify-content: flex-end;
    }

    .message-bubble {
        display: inline-block;
        padding: 10px 14px;
        border-radius: 10px;
        max-width: 75%;
        font-size: 13px;
        line-height: 1.5;
        word-wrap: break-word;
    }

    .message-user .message-bubble {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border-radius: 12px 3px 12px 12px;
    }

    .message-bot .message-bubble {
        background: white;
        color: #1e293b;
        border: 1px solid #cbd5e1;
        border-radius: 3px 12px 12px 12px;
        border-left: 3px solid #667eea;
    }

    /* Scrollbar */
    .chat-box::-webkit-scrollbar {
        width: 6px;
    }

    .chat-box::-webkit-scrollbar-track {
        background: #f1f5f9;
    }

    .chat-box::-webkit-scrollbar-thumb {
        background: #cbd5e1;
        border-radius: 3px;
    }

    .chat-box::-webkit-scrollbar-thumb:hover {
        background: #94a3b8;
    }

    /* Status Bar */
    .status-bar {
        padding: 12px 16px;
        background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%);
        color: #065f46;
        border-left: 4px solid #10b981;
        border-radius: 8px;
        margin-bottom: 16px;
        font-weight: 600;
        font-size: 13px;
    }

    .status-bar.guest {
        background: linear-gradient(135deg, #fef3c7 0%, #fcd34d 100%);
        color: #92400e;
        border-left: 4px solid #f59e0b;
    }
</style>
""",
    unsafe_allow_html=True,
)

# -------------------------
# Helper Functions
# -------------------------
EMAIL_RE = re.compile(r"[^@]+@[^@]+\.[^@]+")


def valid_email(e: str) -> bool:
    return bool(EMAIL_RE.match(e))


def post_chat(message: str, vendor_id=None, vendor_name=None, chat_history=None):
    """Send message to backend unified chatbot."""
    payload = {
        "message": message,
        "vendor_id": vendor_id,
        "vendor_name": vendor_name,
    }
    if chat_history:
        payload["chat_history"] = chat_history

    try:
        r = requests.post(f"{BACKEND_URL}/chat", json=payload, timeout=20)
        return r.status_code, r.json()
    except Exception as e:
        return 500, {"response": f"⚠️ Error: {str(e)}"}


def call_register(name: str, email: str):
    try:
        r = requests.post(
            f"{BACKEND_URL}/vendor/register",
            json={"name": name, "email": email},
            timeout=10,
        )
        return r.status_code, r.json() if r.text else {}
    except Exception as e:
        return 500, {"error": str(e)}


def call_verify(name: str, email: str, code: str):
    try:
        r = requests.post(
            f"{BACKEND_URL}/vendor/verify",
            json={"name": name, "email": email, "code": code},
            timeout=10,
        )
        return r.status_code, r.json() if r.text else {}
    except Exception as e:
        return 500, {"error": str(e)}


def call_login(email: str, vendor_id: str):
    try:
        r = requests.post(
            f"{BACKEND_URL}/vendor/login",
            json={"email": email, "vendor_id": vendor_id},
            timeout=10,
        )
        return r.status_code, r.json() if r.text else {}
    except Exception as e:
        return 500, {"error": str(e)}


# -------------------------
# Header
# -------------------------
st.markdown(
    """
<div class="header-container">
    <h1>🥤 Varun Beverages</h1>
    <p>Unified Vendor Portal - AI Chatbot</p>
</div>
""",
    unsafe_allow_html=True,
)

# =========================================================================
# LOGIN/REGISTER FORMS
# =========================================================================
if not st.session_state.vendor_id:
    if (
        st.session_state.show_register_form
        or st.session_state.show_login_form
        or st.session_state.show_login_choice
        or st.session_state.show_otp_form
    ):

        # Registration Form
        if st.session_state.show_register_form:
            st.markdown("## 🆕 New Vendor Registration")
            with st.form("register_form"):
                company_name = st.text_input(
                    "Company Name", placeholder="e.g., ABC Beverages"
                )
                vendor_name = st.text_input(
                    "Vendor Name", placeholder="e.g., John Doe"
                )
                email = st.text_input(
                    "Email Address", placeholder="e.g., john@abc.com"
                )
                col1, col2 = st.columns(2)
                with col1:
                    submit_reg = st.form_submit_button(
                        "✅ Generate OTP", use_container_width=True
                    )
                with col2:
                    cancel_reg = st.form_submit_button(
                        "❌ Cancel", use_container_width=True
                    )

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
                            st.info(f"📌 Test OTP: {data.get('otp', '123456')}")
                            st.rerun()
                        else:
                            st.error(
                                f"❌ {data.get('error', 'Registration failed')}"
                            )

                if cancel_reg:
                    st.session_state.show_register_form = False
                    st.rerun()

        # OTP Form
        if st.session_state.show_otp_form:
            st.markdown("## 🔐 Verify OTP")
            st.info(f"📧 OTP sent to: {st.session_state.pending_email}")
            with st.form("otp_form"):
                otp_code = st.text_input(
                    "Enter OTP", placeholder="e.g., 123456"
                )
                col1, col2 = st.columns(2)
                with col1:
                    submit_otp = st.form_submit_button(
                        "✅ Verify OTP", use_container_width=True
                    )
                with col2:
                    cancel_otp = st.form_submit_button(
                        "❌ Cancel", use_container_width=True
                    )

                if submit_otp:
                    if not otp_code:
                        st.error("❌ Please enter OTP")
                    else:
                        status, data = call_verify(
                            st.session_state.pending_name,
                            st.session_state.pending_email,
                            otp_code,
                        )
                        if status == 200:
                            st.session_state.vendor_id = data.get("vendor_id")
                            st.session_state.vendor_email = (
                                st.session_state.pending_email
                            )
                            st.session_state.vendor_name = (
                                st.session_state.pending_name
                            )
                            st.session_state.show_otp_form = False
                            st.success("✅ Account created! You're logged in.")
                            st.rerun()
                        else:
                            st.error("❌ Invalid OTP")

                if cancel_otp:
                    st.session_state.show_otp_form = False
                    st.rerun()

            if st.button("🔄 Resend OTP", use_container_width=True, key="resend_otp"):
                status, _ = call_register(
                    st.session_state.pending_name, st.session_state.pending_email
                )
                if status == 200:
                    st.success("✅ OTP resent!")

        # Login Form
        if st.session_state.show_login_form:
            st.markdown("## 🔑 Existing Vendor Login")
            with st.form("login_form"):
                login_email = st.text_input(
                    "Email Address", placeholder="e.g., john@abc.com"
                )
                login_vendor_id = st.text_input(
                    "Vendor ID", placeholder="e.g., VD12345"
                )
                col1, col2 = st.columns(2)
                with col1:
                    submit_login = st.form_submit_button(
                        "✅ Login", use_container_width=True
                    )
                with col2:
                    cancel_login = st.form_submit_button(
                        "❌ Cancel", use_container_width=True
                    )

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
                            st.session_state.vendor_name = data.get(
                                "name", "User"
                            )
                            st.session_state.show_login_form = False
                            st.success("✅ Login successful!")
                            st.rerun()
                        else:
                            st.error("❌ Invalid credentials")

                if cancel_login:
                    st.session_state.show_login_form = False
                    st.rerun()

        # Login Choice
        if st.session_state.show_login_choice:
            st.markdown("### Choose how to proceed:")
            col1, col2 = st.columns(2)
            with col1:
                if st.button(
                    "🆕 New Vendor",
                    use_container_width=True,
                    key="new_vendor_btn",
                ):
                    st.session_state.show_register_form = True
                    st.session_state.show_login_choice = False
                    st.rerun()
            with col2:
                if st.button(
                    "📋 Existing Vendor",
                    use_container_width=True,
                    key="existing_vendor_btn",
                ):
                    st.session_state.show_login_form = True
                    st.session_state.show_login_choice = False
                    st.rerun()
    else:
        st.markdown(
            """
        ### 👋 Welcome to Varun Beverages!
        Login or create an account to get started
        """
        )
        col1, col2 = st.columns(2)
        with col1:
            if st.button(
                "🆕 Create New Account",
                use_container_width=True,
                key="btn_new",
            ):
                st.session_state.show_register_form = True
                st.rerun()
        with col2:
            if st.button(
                "📋 Login with Existing ID",
                use_container_width=True,
                key="btn_login",
            ):
                st.session_state.show_login_form = True
                st.rerun()

# =========================================================================
# MAIN APP (LOGGED IN) - UNIFIED SINGLE CHAT
# =========================================================================
else:
    # Status Bar
    st.markdown(
        f"""
    <div class="status-bar">
        ✅ Logged in as <b>{st.session_state.vendor_name}</b> ({st.session_state.vendor_email})
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.markdown("## 💬 Vendor Assistant Chat")
    st.markdown("I can help you with orders, answer questions, check your order history, and more!")

    st.markdown("---")

    # ===================== UNIFIED CHAT INTERFACE =====================

    # Chat box
    st.markdown('<div class="chat-box">', unsafe_allow_html=True)
    
    if st.session_state.chat_history:
        for msg in st.session_state.chat_history:
            role = msg.get("role")
            content = msg.get("content")
            if role == "user":
                st.markdown(
                    f'<div class="chat-message message-user"><div class="message-bubble">{content}</div></div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f'<div class="chat-message message-bot"><div class="message-bubble">{content}</div></div>',
                    unsafe_allow_html=True,
                )
    else:
        st.markdown(
            '<div style="text-align: center; color: #94a3b8; padding: 40px 10px;">👋 Hi ' 
            + st.session_state.vendor_name 
            + '! How can I help you today?</div>',
            unsafe_allow_html=True,
        )
    
    st.markdown("</div>", unsafe_allow_html=True)

    # Input box
    with st.form("chat_form", clear_on_submit=True):
        col1, col2 = st.columns([5, 1])
        with col1:
            user_msg = st.text_input(
                "Your message",
                placeholder="e.g., show products / I want 20 crates of Pepsi / What's your return policy?",
                label_visibility="collapsed",
                key="chat_input",
            )
        with col2:
            submit_chat = st.form_submit_button(
                "📤", use_container_width=True
            )

    if submit_chat and user_msg:
        msg = user_msg.strip()
        
        # Add user message to history
        st.session_state.chat_history.append(
            {"role": "user", "content": msg}
        )
        
        # Send to backend
        with st.spinner("Thinking..."):
            status, resp = post_chat(
                msg,
                vendor_id=st.session_state.vendor_id,
                vendor_name=st.session_state.vendor_name,
                chat_history=st.session_state.chat_history,
            )
        
        # Get response
        response_text = resp.get(
            "response", "I couldn't process that request. Please try again."
        )
        
        # Add bot response to history
        st.session_state.chat_history.append(
            {"role": "assistant", "content": response_text}
        )
        
        # ============================================================
        # CHECK FOR PAYMENT LINK IN RESPONSE
        # ============================================================
        payment_link = resp.get("payment_link")
        order_id = resp.get("order_id")
        
        if payment_link:
            st.success(f"✅ Payment link generated! Order ID: {order_id}")
            st.markdown(f"""
### 💳 Complete Your Payment

🆔 **Order ID:** {order_id}

🔗 **[Click here to proceed to payment]({payment_link})**

Once you complete the payment, your order will be confirmed!
""")
        
        st.rerun()

    # Clear history button
    st.markdown("---")
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col2:
        if st.button("🗑️ Clear Chat", use_container_width=True, key="clear_chat_btn"):
            st.session_state.chat_history = []
            st.rerun()
    
    with col3:
        if st.button("🚪 Logout", use_container_width=True, key="logout_btn"):
            st.session_state.vendor_id = None
            st.session_state.vendor_email = None
            st.session_state.vendor_name = None
            st.session_state.chat_history = []
            st.rerun()

# Footer
st.markdown(
    """
---
<div style="text-align: center; color: #64748b; font-size: 12px;">
    🥤 Varun Beverages Vendor Portal | Unified AI Chatbot v3.0 | © 2025
</div>
""",
    unsafe_allow_html=True,
)