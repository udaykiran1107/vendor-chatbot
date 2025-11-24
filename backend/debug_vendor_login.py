#!/usr/bin/env python3
"""
Debug script to check vendor login issue
Run from backend folder: python debug_vendor_login.py
"""

import sqlite3
import os

DB_PATH = "bookings.db"

if not os.path.exists(DB_PATH):
    print("❌ Database not found!")
    exit(1)

print("=" * 70)
print("🔍 DEBUG: Vendor Login Issue")
print("=" * 70)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Check if vendor exists
email = "vinnyvirat1@gmail.com"
vendor_id = "VD75548"

print(f"\n🔎 Looking for vendor:")
print(f"   Email: {email}")
print(f"   Vendor ID: {vendor_id}")

print("\n1️⃣ Check all vendors in database:")
try:
    cursor.execute("SELECT vendor_id, name, email, is_verified FROM vendors")
    vendors = cursor.fetchall()
    
    if vendors:
        for vid, name, vemail, verified in vendors:
            print(f"   [{vid}] {name} | {vemail} | Verified: {verified}")
    else:
        print("   ❌ No vendors found!")
except Exception as e:
    print(f"   Error: {e}")

print(f"\n2️⃣ Check exact vendor ({vendor_id}, {email}):")
try:
    cursor.execute(
        "SELECT vendor_id, name, email, is_verified FROM vendors WHERE email = ? AND vendor_id = ?",
        (email, vendor_id)
    )
    result = cursor.fetchone()
    
    if result:
        vid, name, vemail, verified = result
        print(f"   ✅ Found!")
        print(f"      Vendor ID: {vid}")
        print(f"      Name: {name}")
        print(f"      Email: {vemail}")
        print(f"      Verified: {verified}")
    else:
        print(f"   ❌ Not found!")
        print(f"\n   Checking if email exists alone:")
        cursor.execute("SELECT vendor_id, email FROM vendors WHERE email = ?", (email,))
        email_result = cursor.fetchone()
        if email_result:
            print(f"   ✅ Email exists with ID: {email_result[0]}")
            print(f"   ❌ But ID doesn't match {vendor_id}")
        else:
            print(f"   ❌ Email not found in database")
        
        print(f"\n   Checking if vendor_id exists alone:")
        cursor.execute("SELECT email, vendor_id FROM vendors WHERE vendor_id = ?", (vendor_id,))
        id_result = cursor.fetchone()
        if id_result:
            print(f"   ✅ ID exists with email: {id_result[0]}")
            print(f"   ❌ But email doesn't match {email}")
        else:
            print(f"   ❌ Vendor ID not found in database")

except Exception as e:
    print(f"   Error: {e}")

print(f"\n3️⃣ Database schema (vendors table):")
try:
    cursor.execute("PRAGMA table_info(vendors)")
    columns = cursor.fetchall()
    for col in columns:
        print(f"   {col[1]}: {col[2]}")
except Exception as e:
    print(f"   Error: {e}")

conn.close()

print("\n" + "=" * 70)
print("💡 DIAGNOSIS:")
print("=" * 70)

try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT vendor_id, email FROM vendors WHERE email = ? AND vendor_id = ?", 
                   (email, vendor_id))
    if cursor.fetchone():
        print("✅ Vendor exists with matching email and ID")
        print("\nThe issue might be:")
        print("  • Frontend not sending correct email/ID")
        print("  • Session not persisting vendor_id")
        print("  • get_vendor_by_email_and_id() function has extra checks")
    else:
        print("❌ Vendor NOT found with that email+ID combination")
        print("\nThis is the actual problem!")
        print("\nSolution: Register again or check if registration was saved")
except Exception as e:
    print(f"Error: {e}")
finally:
    conn.close()

print("=" * 70)