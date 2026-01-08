#!/usr/bin/env python3
"""
WhatsApp Webhook Test Script
Tests webhook verification and message processing
"""
import requests
import json
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

BASE_URL = "http://localhost:8000"
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")

def test_webhook_verification():
    """Test webhook verification endpoint"""
    print("🔐 Testing webhook verification...")
    
    # Test successful verification
    params = {
        "hub.mode": "subscribe",
        "hub.verify_token": VERIFY_TOKEN,
        "hub.challenge": "test_challenge_123"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/webhook/", params=params)
        
        if response.status_code == 200 and response.text == "test_challenge_123":
            print("✅ Webhook verification successful!")
            print(f"📋 Response: {response.text}")
        else:
            print(f"❌ Webhook verification failed: {response.status_code}")
            print(f"📋 Response: {response.text}")
    
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed. Make sure the server is running on localhost:8000")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    # Test failed verification
    print("\n🔐 Testing webhook verification with wrong token...")
    params["hub.verify_token"] = "wrong_token"
    
    try:
        response = requests.get(f"{BASE_URL}/webhook/", params=params)
        
        if response.status_code == 403:
            print("✅ Webhook verification correctly rejected wrong token!")
        else:
            print(f"❌ Expected 403, got: {response.status_code}")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def test_message_processing():
    """Test message processing endpoint"""
    print("\n📨 Testing message processing...")
    
    # Test text message
    text_payload = {
        "object": "whatsapp_business_account",
        "entry": [{
            "id": "WHATSAPP_BUSINESS_ACCOUNT_ID",
            "changes": [{
                "value": {
                    "messaging_product": "whatsapp",
                    "metadata": {
                        "display_phone_number": "966501234567",
                        "phone_number_id": "990063140846511"
                    },
                    "contacts": [{
                        "profile": {"name": "Test User"},
                        "wa_id": "966501234567"
                    }],
                    "messages": [{
                        "from": "966501234567",
                        "id": "test_message_id",
                        "timestamp": "1702834567",
                        "text": {"body": "مرحبا"},
                        "type": "text"
                    }]
                },
                "field": "messages"
            }]
        }]
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/webhook/",
            json=text_payload,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print("✅ Text message processing successful!")
            print(f"📋 Response: {response.json()}")
        else:
            print(f"❌ Message processing failed: {response.status_code}")
            print(f"📋 Response: {response.text}")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def test_health_endpoints():
    """Test health check endpoints"""
    print("\n🏥 Testing health endpoints...")
    
    try:
        # Test root endpoint
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ Root endpoint working!")
            print(f"📋 Response: {response.json()}")
        
        # Test health endpoint
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health endpoint working!")
            print(f"📋 Response: {response.json()}")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")

def main():
    """Run all tests"""
    print("🧪 WhatsApp Webhook Test Suite")
    print("=" * 50)
    
    if not VERIFY_TOKEN:
        print("❌ VERIFY_TOKEN not found in environment variables!")
        print("Make sure your .env file is configured correctly.")
        return
    
    test_health_endpoints()
    test_webhook_verification()
    test_message_processing()
    
    print("\n" + "=" * 50)
    print("🎯 Test suite completed!")
    print("\nTo test with ngrok:")
    print("1. Start ngrok: ngrok http 8000")
    print("2. Use the HTTPS URL in WhatsApp webhook configuration")
    print("3. Send a message to your WhatsApp Business number")

if __name__ == "__main__":
    main()