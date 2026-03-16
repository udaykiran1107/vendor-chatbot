"""
Vendor Support Knowledge Base - RAG Data
Contains: Policies, Guidelines, FAQs, Return/Refund Info
"""

VENDOR_KNOWLEDGE_BASE = {
    "order_policies": {
        "minimum_order": {
            "question": "What is the minimum order value?",
            "answer": "The minimum order value is ₹5,000. Orders below this amount cannot be processed. However, we offer bulk discounts for orders above ₹50,000."
        },
        "order_processing_time": {
            "question": "How long does it take to process an order?",
            "answer": "Orders are processed within 24 hours of confirmation. You will receive a confirmation email immediately after placing the order. Delivery timeframe depends on your location (typically 2-5 business days for metro, 5-10 days for remote areas)."
        },
        "order_cancellation": {
            "question": "Can I cancel my order after placing it?",
            "answer": "Orders can be cancelled within 2 hours of placement without charges. After 2 hours, a 5% cancellation fee applies. Once the order enters 'processing' status, cancellation is not possible."
        },
        "bulk_orders": {
            "question": "Do you offer special pricing for bulk orders?",
            "answer": "Yes! Bulk order discounts:\n• 5-10 crates: 3%\n• 11-25 crates: 5%\n• 26-50 crates: 8%\n• 50+ crates: 12% + free delivery\nContact our bulk team for custom quotations."
        },
        "order_tracking": {
            "question": "How can I track my order?",
            "answer": "Track your order using your Order ID in the 'My Orders' section of the vendor dashboard. You'll receive SMS/Email updates from confirmation to delivery."
        }
    },

    "refund_policies": {
        "refund_eligibility": {
            "question": "When am I eligible for a refund?",
            "answer": "You are eligible for a refund if:\n1. Order cancelled within 2 hours (full refund)\n2. Damaged or defective products delivered\n3. Wrong items delivered\n4. Delivery delay beyond committed time\n5. Quality issues reported within 24 hours"
        },
        "refund_process": {
            "question": "What is the refund process?",
            "answer": "Refund process:\n1. Initiate request in 'My Orders'\n2. Review within 24-48 hours\n3. Damaged goods pickup scheduled\n4. Refund processed back to original payment method\n5. Credit reflects within 3-5 working days"
        },
        "refund_time": {
            "question": "How long does refund take?",
            "answer": "Refund time:\n• Review: 24-48 hours\n• Approval: 24 hours\n• Processing: 1-2 days\n• Bank credit: 3-5 days\nTotal: 7-10 days"
        },
        "partial_refund": {
            "question": "Can I get a partial refund?",
            "answer": "Partial refunds are available for:\n• Partial cancellations\n• Partially damaged items\n• Quality issues affecting certain products"
        }
    },

    "return_policies": {
        "return_window": {
            "question": "What is the return window for products?",
            "answer": "Return window:\n• Unopened: 7 days\n• Damaged: 24 hours\n• Wrong items: 7 days\n• Opened/used: Not returnable, but eligible for replacement"
        },
        "return_process": {
            "question": "How do I return a product?",
            "answer": "Return process:\n1. Go to My Orders\n2. Select item → Return\n3. Upload photos/videos\n4. Pickup scheduled within 2-3 days\n5. Refund or replacement processed"
        },
        "replacement_policy": {
            "question": "Can I replace products instead of returning?",
            "answer": "Yes, free replacement is available for:\n• Damaged items\n• Wrong products\n• Quality issues\n• Expired items"
        },
        "return_shipping": {
            "question": "Who pays for return shipping?",
            "answer": "Return shipping is 100% free for all scenarios. Pickup will be arranged from your location."
        }
    },

    "company_policies": {
        "privacy_policy": {
            "question": "What is your privacy policy?",
            "answer": "We follow strict privacy standards:\n• Only necessary data is collected\n• No unauthorized sharing\n• Encrypted storage\n• GDPR + Indian Data Protection compliant"
        },
        "terms_conditions": {
            "question": "What are the terms and conditions?",
            "answer": "Key terms:\n• Minimum order: ₹5,000\n• Prices can change with notice\n• Orders for legitimate business use only\n• Resale allowed with license"
        },
        "payment_security": {
            "question": "Is my payment information secure?",
            "answer": "Yes. Payments are SSL-encrypted, PCI DSS compliant, and card details are never stored."
        },
        "dispute_resolution": {
            "question": "How are disputes resolved?",
            "answer": "Dispute steps:\n1. Email support\n2. Investigation\n3. Proposed solution\n4. Escalation if needed\n5. Arbitration for final resolution"
        },
        "data_protection": {
            "question": "How is my data protected?",
            "answer": "Data is protected with encryption, secure servers, limited access, backups, and audit compliance."
        }
    },

    "guidelines": {
        "product_handling": {
            "question": "What are the product handling guidelines?",
            "answer": "Handling guidelines:\n• Store in cool, dry space\n• Keep away from sunlight\n• Do not over-stack heavy items\n• Maintain temperature consistency"
        },
        "delivery_requirements": {
            "question": "What are delivery requirements?",
            "answer": "Delivery requires:\n• Valid address\n• Receiver available\n• Accessible building entrance\n• Working contact number"
        },
        "order_documentation": {
            "question": "What documents do I need for ordering?",
            "answer": "Required documents:\n• GSTIN\n• PAN\n• Address proof\n• Company registration\n• Bank details (for refunds)"
        },
        "communication_guidelines": {
            "question": "What are the communication guidelines?",
            "answer": "Support channels:\n• Email: support@varunbeverages.com\n• Phone: +91-9876543210\n• Chat: 24/7\nPlease share Order ID for faster help."
        }
    },

    "vendor_benefits": {
        "loyalty_program": {
            "question": "Do you have a loyalty program?",
            "answer": "Yes! Earn points for every purchase. Higher tiers unlock extra discounts and benefits."
        },
        "referral_program": {
            "question": "Can I refer other vendors?",
            "answer": "Yes. Earn ₹500 per referral, and referred vendor gets ₹300 discount."
        },
        "seasonal_offers": {
            "question": "What seasonal offers are available?",
            "answer": "Seasonal offers include Diwali discounts, New Year offers, and Summer Sale deals."
        },
        "corporate_packages": {
            "question": "Do you offer corporate packages?",
            "answer": "Yes. We provide custom corporate pricing, credit terms, and dedicated account managers."
        }
    },

    "technical_support": {
        "account_issues": {
            "question": "I'm having trouble with my account login",
            "answer": "Try resetting password, clearing cache, or switching browser. Contact support if issue persists."
        },
        "payment_failed": {
            "question": "Payment failed, what should I do?",
            "answer": "Retry after checking bank, card validity, or using a different payment method."
        },
        "app_issues": {
            "question": "The app is not working properly",
            "answer": "Update app, clear cache, restart device, or reinstall the app."
        }
    },

    "general_faqs": {
        "business_model": {
            "question": "What is your business model?",
            "answer": "We are a B2B beverage distributor serving 50,000+ vendors across India."
        },
        "contact_us": {
            "question": "How can I contact Varun Beverages?",
            "answer": "Phone: +91-9876543210\nEmail: support@varunbeverages.com\nChat: 24/7 in app"
        },
        "expansion_plans": {
            "question": "Are you expanding to more locations?",
            "answer": "Yes. We plan to enter 50 new cities by end of 2025."
        }
    }
}


# ------------------------------------------------------------
# Flatten KB for RAG Engine
# ------------------------------------------------------------
FLATTENED_KB = []

for category, items in VENDOR_KNOWLEDGE_BASE.items():
    for key, content in items.items():
        FLATTENED_KB.append({
            "category": category,
            "question": content["question"],
            "answer": content["answer"]
        })
