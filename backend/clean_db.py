#!/usr/bin/env python3
"""
Clean Database - Delete all vendors and OTPs to start fresh
Run from backend folder: python clean_database.py
"""

import sqlite3
import os

DB_PATH = "bookings.db"

if not os.path.exists(DB_PATH):
    print("❌ Database not found at", DB_PATH)
    print("   Make sure you're in the backend folder")
    exit(1)

print("=" * 70)
print("🗑️  CLEAN DATABASE - Remove All Vendor Data")
print("=" * 70)

# Connect to database
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Show current data
print("\n📊 BEFORE CLEANUP:\n")

print("1️⃣ Vendors:")
try:
    cursor.execute("SELECT vendor_id, name, email FROM vendors")
    vendors = cursor.fetchall()
    
    if vendors:
        for vendor_id, name, email in vendors:
            print(f"   - {vendor_id}: {name} ({email})")
        print(f"   Total: {len(vendors)} vendor(s)")
    else:
        print("   ✅ No vendors")
except Exception as e:
    print(f"   Error: {e}")

print("\n2️⃣ Bookings:")
try:
    cursor.execute("SELECT COUNT(*) FROM bookings")
    count = cursor.fetchone()[0]
    print(f"   Total: {count} booking(s)")
except Exception as e:
    print(f"   Error: {e}")

print("\n3️⃣ OTPs:")
try:
    cursor.execute("SELECT email FROM otps")
    otps = cursor.fetchall()
    
    if otps:
        for (email,) in otps:
            print(f"   - {email}")
        print(f"   Total: {len(otps)} OTP(s)")
    else:
        print("   ✅ No OTPs")
except Exception as e:
    print(f"   Error: {e}")

# Ask for confirmation
print("\n" + "=" * 70)
print("⚠️  WARNING: This will DELETE ALL DATA")
print("=" * 70)

confirm = input("\nDo you want to DELETE all vendor data? (yes/no): ").strip().lower()

if confirm != "yes":
    print("❌ Cleanup cancelled")
    conn.close()
    exit(0)

print("\n🗑️  Deleting all data...\n")

# Delete all data
try:
    print("1️⃣ Deleting vendors...")
    cursor.execute("DELETE FROM vendors")
    vendors_deleted = cursor.rowcount
    print(f"   ✅ Deleted {vendors_deleted} vendor(s)")
    
    print("2️⃣ Deleting bookings...")
    cursor.execute("DELETE FROM bookings")
    bookings_deleted = cursor.rowcount
    print(f"   ✅ Deleted {bookings_deleted} booking(s)")
    
    print("3️⃣ Deleting OTPs...")
    cursor.execute("DELETE FROM otps")
    otps_deleted = cursor.rowcount
    print(f"   ✅ Deleted {otps_deleted} OTP(s)")
    
    conn.commit()
    
except Exception as e:
    print(f"❌ Error during cleanup: {e}")
    conn.close()
    exit(1)

# Show final state
print("\n" + "=" * 70)
print("📊 AFTER CLEANUP:\n")

print("1️⃣ Vendors:")
try:
    cursor.execute("SELECT COUNT(*) FROM vendors")
    count = cursor.fetchone()[0]
    print(f"   ✅ Total: {count} vendor(s)")
except Exception as e:
    print(f"   Error: {e}")

print("\n2️⃣ Bookings:")
try:
    cursor.execute("SELECT COUNT(*) FROM bookings")
    count = cursor.fetchone()[0]
    print(f"   ✅ Total: {count} booking(s)")
except Exception as e:
    print(f"   Error: {e}")

print("\n3️⃣ OTPs:")
try:
    cursor.execute("SELECT COUNT(*) FROM otps")
    count = cursor.fetchone()[0]
    print(f"   ✅ Total: {count} OTP(s)")
except Exception as e:
    print(f"   Error: {e}")

conn.close()

print("\n" + "=" * 70)
print("✅ DATABASE CLEANUP COMPLETE!")
print("=" * 70)
print("\nYour database is now fresh and empty!")
print("\nNext steps:")
print("  1. Restart backend: python app.py")
print("  2. Clear browser cache: Ctrl+Shift+Delete")
print("  3. Refresh chatbot: http://localhost:8501")
print("  4. Register new vendor - OTP will be sent!")
print("=" * 70)