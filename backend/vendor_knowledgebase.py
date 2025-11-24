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
            "answer": "Orders are processed within 24 hours of confirmation. You'll receive a confirmation email immediately after placing the order. Delivery timeframe depends on your location (typically 2-5 business days within metro areas, 5-10 days for remote areas)."
        },
        "order_cancellation": {
            "question": "Can I cancel my order after placing it?",
            "answer": "Orders can be cancelled within 2 hours of placement without any charges. After 2 hours, a cancellation fee of 5% of the order value applies. Once the order enters 'processing' status, it cannot be cancelled."
        },
        "bulk_orders": {
            "question": "Do you offer special pricing for bulk orders?",
            "answer": "Yes! We offer attractive discounts on bulk orders:\n• 5-10 crates: 3% discount\n• 11-25 crates: 5% discount\n• 26-50 crates: 8% discount\n• 50+ crates: 12% discount + free delivery\nContact our bulk orders team for custom quotes."
        },
        "order_tracking": {
            "question": "How can I track my order?",
            "answer": "You can track your order 24/7 using your Order ID in the 'My Orders' section of your vendor dashboard. You'll receive SMS/Email updates at each stage: Order Confirmed → Processing → Dispatched → Out for Delivery → Delivered."
        }
    },
    
    "refund_policies": {
        "refund_eligibility": {
            "question": "When am I eligible for a refund?",
            "answer": "You are eligible for refund in these cases:\n1. Order cancelled within 2 hours of placement (full refund)\n2. Defective/damaged products on delivery (full product refund)\n3. Wrong products delivered (full refund + redelivery)\n4. Order not delivered within promised timeframe (full refund after 7 days)\n5. Quality issues reported within 24 hours of delivery"
        },
        "refund_process": {
            "question": "What is the refund process?",
            "answer": "Refund Process:\n1. Initiate refund request in 'My Orders' section\n2. Our team reviews and approves (24-48 hours)\n3. For damaged goods, we arrange pickup from your location\n4. Refund is processed to your original payment method\n5. Refund appears in your account within 3-5 business days\n\nNote: All refunds are processed within 7 days of approval."
        },
        "refund_time": {
            "question": "How long does refund take?",
            "answer": "Refund timeline:\n• Request Review: 24-48 hours\n• Approval: 24 hours\n• Processing: 1-2 business days\n• Credit to Account: 3-5 business days (bank dependent)\n\nTotal: 7-10 business days maximum. For urgent refunds, contact support@varunbeverages.com"
        },
        "partial_refund": {
            "question": "Can I get a partial refund?",
            "answer": "Partial refunds are available for:\n1. Partial order cancellation (cancellable items only)\n2. Partial damage to order (refund for damaged items only)\n3. Quality issues on specific products\n\nPartial refunds follow the same timeline as full refunds. Contact support for partial refund requests."
        }
    },
    
    "return_policies": {
        "return_window": {
            "question": "What is the return window for products?",
            "answer": "Return Window:\n• Unopened Products: 7 days from delivery\n• Opened/Partially Used: Not eligible for return (but eligible for replacement)\n• Damaged Products: Return within 24 hours of delivery\n• Wrong Products: Return within 7 days of delivery\n\nReturns are free of charge. We arrange pickup from your location."
        },
        "return_process": {
            "question": "How do I return a product?",
            "answer": "Return Process:\n1. Go to 'My Orders' → Select product to return\n2. Select reason: Damaged, Wrong Product, or Quality Issue\n3. Upload photos/video if applicable\n4. Submit return request\n5. We schedule pickup (within 2-3 business days)\n6. Once received, refund/replacement is processed\n\nAll returns are pre-paid (no cost to you)"
        },
        "replacement_policy": {
            "question": "Can I replace products instead of returning?",
            "answer": "Yes! Replacement is available for:\n1. Damaged products (free replacement)\n2. Wrong products delivered (free replacement)\n3. Quality issues (free replacement)\n4. Expired products (if beyond best-before date)\n\nReplacement is shipped within 3-5 business days at no extra cost."
        },
        "return_shipping": {
            "question": "Who pays for return shipping?",
            "answer": "Varun Beverages pays for return shipping in all cases:\n✅ Damaged products - Free return shipping\n✅ Wrong products - Free return shipping  \n✅ Quality issues - Free return shipping\n✅ Product defects - Free return shipping\n\nWe arrange pickup from your location. You don't need to do anything."
        }
    },
    
    "company_policies": {
        "privacy_policy": {
            "question": "What is your privacy policy?",
            "answer": "Privacy Policy:\n• We collect only necessary information for order processing\n• Your personal data is encrypted and secured\n• We never share your information with third parties without consent\n• You can request data deletion anytime\n• Compliance: GDPR, CCPA, and Indian Data Protection Act\n\nFull policy: https://varunbeverages.com/privacy"
        },
        "terms_conditions": {
            "question": "What are the terms and conditions?",
            "answer": "Key Terms:\n• Orders must be for legitimate business purposes\n• Resale is allowed with proper licensing\n• Minimum order value: ₹5,000\n• Prices are subject to change with 7-day notice\n• We reserve right to refuse orders that violate terms\n• Disputes resolved through arbitration\n\nFull terms: https://varunbeverages.com/terms"
        },
        "payment_security": {
            "question": "Is my payment information secure?",
            "answer": "Payment Security:\n✅ SSL Encryption: All payments are encrypted\n✅ PCI DSS Compliant: Meets highest security standards\n✅ No Card Storage: We don't store card details\n✅ Secured Gateway: RazorPay/PayU payment processing\n✅ Fraud Detection: AI-powered fraud prevention\n\nYour payment information is completely safe with us."
        },
        "dispute_resolution": {
            "question": "How are disputes resolved?",
            "answer": "Dispute Resolution Process:\n1. Contact Support: Email support@varunbeverages.com with details\n2. Investigation: Our team investigates within 48 hours\n3. Resolution: We propose fair solution (refund, replacement, etc.)\n4. Appeal: Unsatisfied? Escalate to Manager\n5. Arbitration: Final disputes go to neutral arbitrator\n\nMost disputes resolved within 10 days."
        },
        "data_protection": {
            "question": "How is my data protected?",
            "answer": "Data Protection Measures:\n• Bank-level encryption\n• Regular security audits\n• Secure data centers with backup\n• Limited employee access (need-to-know basis)\n• Automatic data deletion (2 years after account closure)\n• Compliance with Data Protection Act\n\nWe take your privacy seriously."
        }
    },
    
    "guidelines": {
        "product_handling": {
            "question": "What are the product handling guidelines?",
            "answer": "Product Handling Guidelines:\n1. Storage: Keep products in cool, dry place (15-25°C)\n2. Moisture: Avoid humid environments\n3. Sunlight: Store away from direct sunlight\n4. Temperature: Maintain consistent temperature\n5. Stacking: Don't stack heavy items on top\n6. Ventilation: Ensure proper air circulation\n7. Shelf Life: Check best-before date before use\n\nProper handling ensures product quality and safety."
        },
        "delivery_requirements": {
            "question": "What are delivery requirements?",
            "answer": "Delivery Requirements:\n✓ Valid delivery address required\n✓ Someone must be available to receive\n✓ Address accessible for delivery vehicles\n✓ Contact number for delivery coordination\n✓ Building security clearance if applicable\n✓ Proper packaging inspection on delivery\n✓ Return damaged goods immediately\n\nFailure to meet requirements may cause delivery delays."
        },
        "order_documentation": {
            "question": "What documents do I need for ordering?",
            "answer": "Order Documentation:\n• Valid Business License/GSTIN (for GST invoice)\n• PAN Card (for account verification)\n• Address Proof (utility bill, lease agreement)\n• Bank Account Details (for refunds)\n• Company Registration Certificate (for bulk orders)\n\nOptional: Food License (for resale), Trade License (B2B)"
        },
        "communication_guidelines": {
            "question": "What are the communication guidelines?",
            "answer": "Communication Guidelines:\n📧 Email: support@varunbeverages.com (Response: 24 hours)\n📞 Phone: +91-9876543210 (9 AM - 6 PM, Mon-Fri)\n💬 Chat: Available 24/7 in app\n🔔 Notifications: Opt-in for order updates\n\nBe respectful and clear in communication. Provide Order ID for faster resolution."
        }
    },
    
    "vendor_benefits": {
        "loyalty_program": {
            "question": "Do you have a loyalty program?",
            "answer": "Loyalty Program Benefits:\n✨ Points on every purchase: 1 point = ₹1 spent\n💰 Redeem Points: 100 points = ₹50 discount\n🎁 Exclusive Offers: VIP members get 10% discount\n🎉 Birthday Bonus: 500 bonus points on birthday\n📈 Tier Benefits:\n  • Silver (5,000 points): 5% discount\n  • Gold (10,000 points): 8% discount + Free delivery\n  • Platinum (20,000 points): 12% discount + Priority support"
        },
        "referral_program": {
            "question": "Can I refer other vendors?",
            "answer": "Referral Program:\n💸 Earn ₹500 for each referral\n📩 Get referral link from dashboard\n✅ Your friend gets ₹300 discount on first order\n🎁 Bonus: Both earn points after first purchase\n📊 No limit on referrals!\n\nHow: Share link → Friend signs up → Both get rewards!\nMinimum order ₹5,000 for referral bonus."
        },
        "seasonal_offers": {
            "question": "What seasonal offers are available?",
            "answer": "Seasonal Offers:\n🎄 Diwali Sale: Up to 20% discount (Oct-Nov)\n🎊 New Year: 15% off on bulk orders (Dec-Jan)\n☀️ Summer Sale: 10% discount (Mar-May)\n🌧️ Monsoon: Free delivery on orders >₹25,000 (Jun-Aug)\n🎁 Festival Offers: Special pricing on holidays\n📢 Newsletter: Subscribe for exclusive early-bird offers"
        },
        "corporate_packages": {
            "question": "Do you offer corporate packages?",
            "answer": "Corporate Package Options:\n🏢 Customized pricing for bulk orders\n📦 Dedicated account manager\n💳 Extended credit terms (30-60 days)\n🚚 Free delivery on all orders\n📊 Monthly billing and reporting\n🎯 Custom product bundles\n\nContact: corporate@varunbeverages.com\nMinimum commitment: ₹1,00,000/month"
        }
    },
    
    "technical_support": {
        "account_issues": {
            "question": "I'm having trouble with my account login",
            "answer": "Account Login Issues:\n1. Check email/password\n2. Clear browser cookies & cache\n3. Try 'Forgot Password' option\n4. Ensure JavaScript is enabled\n5. Try different browser\n6. Check internet connection\n\nStill having issues? Contact: support@varunbeverages.com\nWe'll help you within 2 hours."
        },
        "payment_failed": {
            "question": "Payment failed, what should I do?",
            "answer": "Payment Failed Solutions:\n✓ Check your bank account for deduction\n✓ Try different payment method\n✓ Ensure card is not expired\n✓ Contact your bank for restrictions\n✓ Try after 2 hours (server issues)\n✓ Clear cookies and try again\n\nIf deducted but failed: Refund auto-processed within 24 hours.\nContact support if issue persists."
        },
        "app_issues": {
            "question": "The app is not working properly",
            "answer": "App Troubleshooting:\n1. Update app to latest version\n2. Clear app cache: Settings → Apps → Varun → Storage → Clear Cache\n3. Restart app\n4. Restart phone\n5. Check internet connection\n6. Uninstall and reinstall if needed\n\nFor persistent issues:\n📧 Email: support@varunbeverages.com\n📱 Attach: Screenshot + Device model + App version"
        }
    },
    
    "general_faqs": {
        "business_model": {
            "question": "What is your business model?",
            "answer": "Business Model:\nVarun Beverages is a B2B beverage distributor connecting retailers, restaurants, and businesses with premium beverages.\n\n✅ Direct from manufacturer\n✅ Competitive wholesale prices\n✅ Flexible quantities\n✅ Reliable delivery\n✅ Quality guaranteed\n\nWe serve 50,000+ vendors across India with 1,000+ products."
        },
        "contact_us": {
            "question": "How can I contact Varun Beverages?",
            "answer": "Contact Information:\n📞 Phone: +91-9876543210 (9 AM - 6 PM)\n📧 Email: support@varunbeverages.com\n💬 Chat: 24/7 in app\n📍 Address: Varun Beverages Ltd, 123 Commercial Ave, Mumbai\n🌐 Website: www.varunbeverages.com\n\nResponse time: 2-4 hours for all queries"
        },
        "expansion_plans": {
            "question": "Are you expanding to more locations?",
            "answer": "Expansion Plans:\n✅ 50 new cities by end of 2025\n✅ International operations starting 2026\n✅ New product categories coming soon\n✅ Enhanced logistics network\n✅ Same-day delivery in major metros\n\nStay tuned for announcements!"
        }
    }
}

# Flatten knowledge base for easier RAG retrieval
FLATTENED_KB = []
for category, items in VENDOR_KNOWLEDGE_BASE.items():
    for key, content in items.items():
        FLATTENED_KB.append({
            "category": category,
            "question": content["question"],
            "answer": content["answer"],
            "keywords": content["question"].lower().split()
        })