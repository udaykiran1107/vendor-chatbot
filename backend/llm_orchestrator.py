
"""
llm_orchestrator.py — Fully fixed unified orchestration layer
"""

import os
import json
import re
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENAI_API_KEY", "")
client = None
try:
    if API_KEY:
        from openai import OpenAI
        client = OpenAI(api_key=API_KEY)
except:
    client = None


FUNCTIONS = [
    {"name": "add_to_cart"},
    {"name": "set_address"},
    {"name": "confirm_order"},
    {"name": "generate_payment"},
    {"name": "answer_query"},
    {"name": "show_products"},
    {"name": "get_order_history"},
    {"name": "get_order_status"},
]


SYSTEM_PROMPT = """
You are the Unified AI Vendor Assistant.
You MUST choose correct function names based on request:

- Order: return add_to_cart
- Confirm: confirm_order
- Payment: generate_payment
- History: get_order_history
- Status: get_order_status
- Products: show_products
- Support: answer_query (use RAG)
"""

# ------------------------------
# Heuristic fallback (no API key)
# ------------------------------
def heuristic(user_message):
    m = user_message.lower()

    # order patterns
    qty = re.findall(r"(\d+)\s+(.*)", m)
    if qty:
        product = qty[0][1].strip().split()[0]
        return {
            "type": "function",
            "name": "add_to_cart",
            "args": {"items": [{"product_key": product, "quantity": int(qty[0][0])}]}
        }

    if "show products" in m or "catalog" in m:
        return {"type": "function", "name": "show_products", "args": {}}

    if "order history" in m or "my orders" in m:
        return {"type": "function", "name": "get_order_history", "args": {}}

    if "status" in m or "track" in m:
        oid = re.findall(r"(ord[a-z0-9]+)", m)
        return {"type": "function", "name": "get_order_status", "args": {"order_id": oid[0] if oid else ""}}

    if any(k in m for k in ["refund", "gst", "invoice", "return", "delivery"]):
        return {
            "type": "function",
            "name": "answer_query",
            "args": {"query": user_message}
        }

    if m.strip() in ["hi", "hello", "hey"]:
        return {"type": "text", "content": "Hello! How can I help you today?"}

    return {"type": "text", "content": "I'm here to help with orders and support!"}


# ---------------------------
# LLM call
# ---------------------------
def ask_llm(user_message, cart_obj=None, chat_history=None):
    if client is None:
        return heuristic(user_message)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if chat_history:
        messages.extend(chat_history[-6:])

    messages.append({"role": "user", "content": user_message})

    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            functions=FUNCTIONS,
            function_call="auto"
        )
        msg = completion.choices[0].message

        if getattr(msg, "function_call", None):
            return {
                "type": "function",
                "name": msg.function_call.name,
                "args": json.loads(msg.function_call.arguments or "{}")
            }

        return {"type": "text", "content": msg.content}

    except Exception as e:
        return heuristic(user_message)


# ------------------------------
# Unified handler
# ------------------------------
def handle_unified_message(user_message, cart_obj=None, chat_history=None):
    return ask_llm(
        user_message=user_message,
        cart_obj=cart_obj,
        chat_history=chat_history
    )
