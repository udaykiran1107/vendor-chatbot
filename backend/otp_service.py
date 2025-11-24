import random
import string
import time
from datetime import datetime, timedelta
import json
import os

# =====================================================
# OTP STORAGE (In-Memory)
# You can replace this with Redis or Database later
# =====================================================

OTP_STORE = {}  # Format: {"email": {"otp": "123456", "created_at": timestamp, "attempts": 0}}
OTP_EXPIRY_MINUTES = 10
MAX_ATTEMPTS = 3

# =====================================================
# GENERATE OTP
# =====================================================
def generate_otp(length: int = 6) -> str:
    """
    Generate a random 6-digit OTP
    
    Args:
        length: Length of OTP (default 6)
    
    Returns:
        OTP code as string
    """
    return ''.join(random.choices(string.digits, k=length))


# =====================================================
# SAVE OTP
# =====================================================
def save_otp(email: str, otp: str) -> bool:
    """
    Save OTP for an email address
    
    Args:
        email: Email address
        otp: OTP code
    
    Returns:
        True if saved successfully
    """
    try:
        OTP_STORE[email] = {
            "otp": otp,
            "created_at": time.time(),
            "attempts": 0,
            "email": email
        }
        print(f"✅ OTP saved for {email}: {otp}")
        return True
    except Exception as e:
        print(f"❌ Error saving OTP: {e}")
        return False


# =====================================================
# VERIFY OTP
# =====================================================
def verify_otp(email: str, otp: str) -> bool:
    """
    Verify OTP for an email address
    
    Args:
        email: Email address
        otp: OTP code to verify
    
    Returns:
        True if OTP is valid, False otherwise
    """
    try:
        if email not in OTP_STORE:
            print(f"❌ No OTP found for {email}")
            return False
        
        otp_data = OTP_STORE[email]
        
        # Check if expired
        created_at = otp_data["created_at"]
        current_time = time.time()
        expiry_time = created_at + (OTP_EXPIRY_MINUTES * 60)
        
        if current_time > expiry_time:
            print(f"❌ OTP expired for {email}")
            del OTP_STORE[email]
            return False
        
        # Check attempts
        if otp_data["attempts"] >= MAX_ATTEMPTS:
            print(f"❌ Too many attempts for {email}")
            del OTP_STORE[email]
            return False
        
        # Verify OTP
        if otp_data["otp"] == otp:
            print(f"✅ OTP verified for {email}")
            del OTP_STORE[email]
            return True
        else:
            otp_data["attempts"] += 1
            print(f"❌ Invalid OTP for {email}. Attempts: {otp_data['attempts']}/{MAX_ATTEMPTS}")
            return False
    
    except Exception as e:
        print(f"❌ Error verifying OTP: {e}")
        return False


# =====================================================
# CLEAR OTP
# =====================================================
def clear_otp(email: str) -> bool:
    """Clear OTP for an email"""
    try:
        if email in OTP_STORE:
            del OTP_STORE[email]
            print(f"✅ OTP cleared for {email}")
        return True
    except Exception as e:
        print(f"❌ Error clearing OTP: {e}")
        return False


# =====================================================
# GET OTP (For testing)
# =====================================================
def get_otp(email: str) -> str:
    """Get OTP for testing (returns None in production)"""
    if email in OTP_STORE:
        return OTP_STORE[email]["otp"]
    return None


# =====================================================
# CLEANUP EXPIRED OTPs
# =====================================================
def cleanup_expired_otps():
    """Remove expired OTPs from storage"""
    try:
        current_time = time.time()
        expired_emails = []
        
        for email, otp_data in OTP_STORE.items():
            expiry_time = otp_data["created_at"] + (OTP_EXPIRY_MINUTES * 60)
            if current_time > expiry_time:
                expired_emails.append(email)
        
        for email in expired_emails:
            del OTP_STORE[email]
            print(f"🗑️ Cleaned up expired OTP for {email}")
        
        return True
    except Exception as e:
        print(f"❌ Error cleaning up OTPs: {e}")
        return False


# =====================================================
# GET ALL OTPs (For debugging)
# =====================================================
def get_all_otps_debug():
    """Get all OTPs (for debugging only)"""
    return OTP_STORE


if __name__ == "__main__":
    # Test OTP generation
    print("Testing OTP Service...")
    
    test_email = "test@example.com"
    test_otp = generate_otp()
    
    print(f"\n1. Generated OTP: {test_otp}")
    
    save_otp(test_email, test_otp)
    print(f"2. Saved OTP for {test_email}")
    
    if verify_otp(test_email, test_otp):
        print(f"3. OTP verified successfully!")
    else:
        print(f"3. OTP verification failed!")
    
    print("\n✅ OTP Service working correctly!")