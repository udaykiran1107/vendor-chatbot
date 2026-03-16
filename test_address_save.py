"""
Test script to verify address saving and retrieval
"""

import sys
sys.path.append('backend')

from models import save_address, get_vendor_address

# Test data
test_vendor_id = "VND-89A7FG51"
test_order_id = "ORD-TEST123"
test_address = {
    'address_line1': 'Flat 210, Kavuri Hills',
    'address_line2': '',
    'city': 'Hyderabad',
    'state': 'Telangana',
    'pincode': '500081'
}

print("\n" + "="*70)
print("🧪 TESTING ADDRESS SAVE & RETRIEVAL")
print("="*70)

# Test 1: Save address
print(f"\n1️⃣ Saving address for vendor {test_vendor_id}...")
result = save_address(
    test_order_id,
    test_vendor_id,
    test_address['address_line1'],
    test_address['address_line2'],
    test_address['city'],
    test_address['state'],
    test_address['pincode']
)

if result:
    print(f"✅ Address saved successfully!")
else:
    print(f"❌ Failed to save address!")

# Test 2: Retrieve address
print(f"\n2️⃣ Retrieving saved address for vendor {test_vendor_id}...")
retrieved = get_vendor_address(test_vendor_id)

if retrieved:
    print(f"✅ Address retrieved successfully!")
    print(f"\n📍 Retrieved Address:")
    print(f"   Line 1: {retrieved.get('address_line1')}")
    print(f"   Line 2: {retrieved.get('address_line2')}")
    print(f"   City: {retrieved.get('city')}")
    print(f"   State: {retrieved.get('state')}")
    print(f"   Pincode: {retrieved.get('pincode')}")
else:
    print(f"❌ No address found for vendor!")

print("\n" + "="*70)
print("✅ TEST COMPLETED")
print("="*70 + "\n")
