"""
Test script to create and upload a BULK Excel order (200 items)
Demonstrates the bot's ability to handle large-scale orders
"""

import pandas as pd
import requests
import base64
import io

# Create a bulk order Excel file with 200 rows
def create_bulk_order_excel():
    """Create Excel file with 200 order rows"""
    
    products = [
        "Pepsi", "7UP", "Mountain Dew", "Mirinda", "Sting", "Miranda",
        "Aquafina Water", "Tropicana Juices", "Lays Potato Chips",
        "Kurkure Snacks", "Doritos", "Quaker Oats"
    ]
    
    # Generate 200 rows of orders
    data = []
    for i in range(200):
        product = products[i % len(products)]
        quantity = (i % 20) + 5  # Quantities between 5-24
        unit = "crate" if i % 3 != 0 else "box"
        
        data.append({
            "Product": product,
            "Quantity": quantity,
            "Unit": unit
        })
    
    df = pd.DataFrame(data)
    
    # Save to Excel
    excel_buffer = io.BytesIO()
    df.to_excel(excel_buffer, index=False, engine='openpyxl')
    excel_buffer.seek(0)
    
    print(f"✅ Created bulk order Excel with {len(df)} rows")
    print(f"   Products: {df['Product'].nunique()} unique items")
    print(f"   Total quantity: {df['Quantity'].sum()} units")
    
    return excel_buffer.getvalue()


def test_bulk_excel_upload():
    """Test uploading bulk Excel order"""
    
    print("\n" + "="*70)
    print("🧪 TESTING BULK EXCEL ORDER UPLOAD (200 ITEMS)")
    print("="*70 + "\n")
    
    # Create bulk Excel file
    excel_bytes = create_bulk_order_excel()
    excel_base64 = base64.b64encode(excel_bytes).decode('utf-8')
    
    # Prepare request
    test_data = {
        "excel_data": excel_base64,
        "filename": "bulk_order_200_items.xlsx",
        "vendor_id": "VB001",
        "vendor_name": "Test Vendor",
        "chat_history": []
    }
    
    print("\n📤 Uploading bulk Excel file to chatbot...")
    print(f"   File: bulk_order_200_items.xlsx")
    print(f"   Size: {len(excel_bytes)} bytes")
    
    try:
        response = requests.post(
            'http://127.0.0.1:8787/chat/excel',
            json=test_data,
            timeout=60  # Longer timeout for bulk processing
        )
        
        if response.status_code == 200:
            result = response.json()
            
            print("\n✅ BULK ORDER PROCESSED SUCCESSFULLY!\n")
            print("="*70)
            print("📊 EXTRACTED ORDER DATA:")
            print("="*70)
            print(result.get('extracted_text', 'N/A')[:500])
            print("\n...")
            print("="*70)
            print("\n🤖 BOT RESPONSE:")
            print("="*70)
            print(result.get('response', 'N/A'))
            print("="*70)
            
            if 'payment_link' in result:
                print(f"\n💳 Payment Link: {result['payment_link']}")
                print(f"📝 Order ID: {result['order_id']}")
            
            print("\n✅ Test completed successfully!")
            
        else:
            print(f"\n❌ Error: {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    test_bulk_excel_upload()
