#!/usr/bin/env python3
"""
Quick fix to mark vendor as verified
Run from backend folder: python mark_vendor_verified.py
"""

import sqlite3
import os

DB_PATH = "bookings.db"

if not os.path.exists(DB_PATH):
    print("❌ Database not found!")
    exit(1)

print("=" * 70)
print("🔧 MARK VENDOR AS VERIFIED")
print("=" * 70)

email = "vinnyvirat1@gmail.com"

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Check before
print(f"\n1️⃣ Before update:")
cursor.execute("SELECT vendor_id, is_verified FROM vendors WHERE email = ?", (email,))
result = cursor.fetchone()
if result:
    print(f"   Vendor ID: {result[0]}")
    print(f"   is_verified: {result[1]}")
else:
    print(f"   ❌ Vendor not found!")
    conn.close()
    exit(1)

# Update
print(f"\n2️⃣ Updating...")
cursor.execute("""
    UPDATE vendors 
    SET is_verified = 1 
    WHERE email = ?
""", (email,))
conn.commit()
print(f"   ✅ Updated!")

# Check after
print(f"\n3️⃣ After update:")
cursor.execute("SELECT vendor_id, is_verified FROM vendors WHERE email = ?", (email,))
result = cursor.fetchone()
if result:
    print(f"   Vendor ID: {result[0]}")
    print(f"   is_verified: {result[1]} ✅")
else:
    print(f"   ❌ Error!")

conn.close()

print("\n" + "=" * 70)
print("✅ VENDOR MARKED AS VERIFIED!")
print("=" * 70)
print("\nNow you can login!")
print("Email: vinnyvirat1@gmail.com")
print("Vendor ID: VD75548")
print("=" * 70)