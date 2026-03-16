#!/usr/bin/env python3
"""
Test Excel upload functionality
"""

import pandas as pd
import base64
import io
import requests
import json

def create_test_excel():
    """Create a test Excel file with order data"""
    data = {
        'Product': ['Pepsi', '7UP', 'Mountain Dew', 'Lays', 'Kurkure'],
        'Quantity': [20, 15, 10, 5, 8],
        'Unit': ['crates', 'crates', 'crates', 'boxes', 'boxes']
    }
    
    df = pd.DataFrame(data)
    
    # Save to BytesIO buffer
    buffer = io.BytesIO()
    df.to_excel(buffer, index=False, engine='openpyxl')
    buffer.seek(0)
    
    return buffer.getvalue()

def test_excel_processing():
    """Test the Excel processing functionality"""
    print("🧪 Testing Excel Upload Functionality")
    
    # Create test Excel file
    excel_bytes = create_test_excel()
    excel_base64 = base64.b64encode(excel_bytes).decode('utf-8')
    
    print(f"✅ Created test Excel file ({len(excel_bytes)} bytes)")
    
    # Test the processing functions directly
    try:
        import sys
        sys.path.append('backend')
        from app import process_excel_file, extract_order_from_dataframe, analyze_excel_with_ai
        
        # Test Excel processing
        extracted_text = process_excel_file(excel_bytes, 'test_order.xlsx')
        
        if extracted_text:
            print(f"✅ Excel processing successful!")
            print(f"📊 Extracted text: {extracted_text}")
        else:
            print("❌ Excel processing failed")
            
    except Exception as e:
        print(f"❌ Error testing Excel processing: {e}")
        import traceback
        traceback.print_exc()

def test_excel_endpoint():
    """Test the Excel endpoint via HTTP"""
    print("\n🌐 Testing Excel HTTP Endpoint")
    
    try:
        # Create test Excel file
        excel_bytes = create_test_excel()
        excel_base64 = base64.b64encode(excel_bytes).decode('utf-8')
        
        # Test data
        test_data = {
            'excel_data': excel_base64,
            'filename': 'test_order.xlsx',
            'vendor_id': 'VND-TEST123',
            'vendor_name': 'Test Vendor',
            'chat_history': []
        }
        
        # Make request to local server (if running)
        try:
            response = requests.post(
                'http://127.0.0.1:8787/chat/excel',
                json=test_data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                print(f"✅ HTTP endpoint test successful!")
                print(f"📊 Response: {json.dumps(result, indent=2)}")
            else:
                print(f"❌ HTTP endpoint returned {response.status_code}")
                print(f"Response: {response.text}")
                
        except requests.exceptions.ConnectionError:
            print("⚠️ Server not running - skipping HTTP test")
            print("   Start server with: python backend/app.py")
            
    except Exception as e:
        print(f"❌ Error testing HTTP endpoint: {e}")

if __name__ == "__main__":
    test_excel_processing()
    test_excel_endpoint()
    print("\n🎉 Excel upload functionality testing complete!")