import requests
import os
import uuid
from dotenv import load_dotenv
load_dotenv()

print("\n====== CASHFREE ENV DEBUG ======")
print("CASHFREE_APP_ID:", os.getenv("CASHFREE_APP_ID"))
print("CASHFREE_SECRET:", os.getenv("CASHFREE_SECRET"))
print("================================\n")

APP_ID = os.getenv("CASHFREE_APP_ID")
SECRET = os.getenv("CASHFREE_SECRET")

BASE_URL = "https://sandbox.cashfree.com/pg"

def generate_payment_link(order_id, amount, customer_name, customer_email):
    try:
        headers = {
            "Content-Type": "application/json",
            "x-client-id": APP_ID,
            "x-client-secret": SECRET,
            "x-api-version": "2022-09-01",
            "x-environment": "sandbox"
        }

        payload = {
            "order_id": order_id,
            "order_amount": float(amount),
            "order_currency": "INR",
            "customer_details": {
                "customer_id": str(uuid.uuid4()),
                "customer_name": customer_name,
                "customer_email": customer_email,
                "customer_phone": "9999999999"
            }
        }

        # Step 1: Create order in Cashfree
        response = requests.post(
            f"{BASE_URL}/orders",
            json=payload,
            headers=headers
        )

        print("Cashfree Response:", response.json())

        res = response.json()

        # Step 2: If payment session exists -> generate payment link
        if response.status_code == 200 and "payment_session_id" in res:
            session_id = res["payment_session_id"]
            return f"https://payments-test.cashfree.com/pg/view/payment/{session_id}"

        return None

    except Exception as e:
        print("Error while generating payment link:", e)
        return None
