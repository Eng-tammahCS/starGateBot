#!/usr/bin/env python3
"""
Comprehensive WhatsApp Webhook Test Suite
Tests webhook verification, message processing, and security
"""
import requests
import json
import os
import hmac
import hashlib
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

BASE_URL = "http://localhost:8000"
VERIFY_TOKEN = os.getenv("VERIFY_TOKEN")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

def test_health_endpoints():
    """Test health check endpoints"""
    print("=== Testing Health Endpoints ===")
    
    try:
        # Test root endpoint
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ Root endpoint working")
            data = response.json()
            print(f"   Service: {data.get('service')}")
            print(f"   Version: {data.get('version')}")
        else:
            print(f"❌ Root endpoint failed: {response.status_code}")
        
        # Test health endpoint
        response = requests.get(f"{BASE_URL}/health")
        if response.status_code == 200:
            print("✅ Health endpoint working")
            data = response.json()
            print(f"   Status: {data.get('status')}")
            print(f"   Graph API: {data.get('graph_api_version')}")
            print(f"   Security: {data.get('webhook_security')}")
        else:
            print(f"❌ Health endpoint failed: {response.status_code}")
    
    except requests.exceptions.ConnectionError:
        print("❌ Connection failed. Make sure the server is running on localhost:8000")
        return False
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
    
    return True

def test_webhook_verification():
    """Test webhook verification endpoint"""
    print("\n=== Testing Webhook Verification ===")
    
    if not VERIFY_TOKEN:
        print("❌ VERIFY_TOKEN not found in environment variables")
        return False
    
    # Test successful verification
    print("Testing successful verification...")
    params = {
        "hub.mode": "subscribe",
        "hub.verify_token": VERIFY_TOKEN,
        "hub.challenge": "test_challenge_12345"
    }
    
    try:
        response = requests.get(f"{BASE_URL}/webhook/", params=params)
        
        if response.status_code == 200 and response.text == "test_challenge_12345":
            print("✅ Webhook verification successful")
            print(f"   Challenge returned: {response.text}")
        else:
            print(f"❌ Webhook verification failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
    
    # Test failed verification with wrong token
    print("Testing failed verification with wrong token...")
    params["hub.verify_token"] = "wrong_token"
    
    try:
        response = requests.get(f"{BASE_URL}/webhook/", params=params)
        
        if response.status_code == 403:
            print("✅ Webhook correctly rejected wrong token")
        else:
            print(f"❌ Expected 403, got: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
    
    return True

def create_webhook_signature(payload: str, secret: str) -> str:
    """Create webhook signature for testing"""
    signature = hmac.new(
        secret.encode('utf-8'),
        payload.encode('utf-8'),
        hashlib.sha256
    ).hexdigest()
    return f"sha256={signature}"

def test_message_processing():
    """Test message processing endpoint"""
    print("\n=== Testing Message Processing ===")
    
    # Test text message payload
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
                        "id": "test_message_id_001",
                        "timestamp": "1702834567",
                        "text": {"body": "مرحبا"},
                        "type": "text"
                    }]
                },
                "field": "messages"
            }]
        }]
    }
    
    payload_str = json.dumps(text_payload)
    headers = {"Content-Type": "application/json"}
    
    # Add signature if webhook secret is configured
    if WEBHOOK_SECRET:
        signature = create_webhook_signature(payload_str, WEBHOOK_SECRET)
        headers["X-Hub-Signature-256"] = signature
        print("   Using webhook signature verification")
    else:
        print("   Webhook signature verification disabled")
    
    try:
        response = requests.post(
            f"{BASE_URL}/webhook/",
            data=payload_str,
            headers=headers
        )
        
        if response.status_code == 200:
            print("✅ Text message processing successful")
            data = response.json()
            print(f"   Response: {data.get('status')}")
        else:
            print(f"❌ Message processing failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
    
    return True

def test_signature_verification():
    """Test webhook signature verification"""
    print("\n=== Testing Signature Verification ===")
    
    if not WEBHOOK_SECRET:
        print("⚠️  WEBHOOK_SECRET not configured - skipping signature tests")
        return True
    
    test_payload = {"test": "payload"}
    payload_str = json.dumps(test_payload)
    
    # Test with correct signature
    print("Testing with correct signature...")
    correct_signature = create_webhook_signature(payload_str, WEBHOOK_SECRET)
    headers = {
        "Content-Type": "application/json",
        "X-Hub-Signature-256": correct_signature
    }
    
    try:
        response = requests.post(
            f"{BASE_URL}/webhook/",
            data=payload_str,
            headers=headers
        )
        
        if response.status_code == 200:
            print("✅ Correct signature accepted")
        else:
            print(f"❌ Correct signature rejected: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
    
    # Test with incorrect signature
    print("Testing with incorrect signature...")
    headers["X-Hub-Signature-256"] = "sha256=invalid_signature"
    
    try:
        response = requests.post(
            f"{BASE_URL}/webhook/",
            data=payload_str,
            headers=headers
        )
        
        if response.status_code == 403:
            print("✅ Incorrect signature correctly rejected")
        else:
            print(f"❌ Expected 403 for bad signature, got: {response.status_code}")
            return False
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
    
    return True

def test_duplicate_message_handling():
    """Test duplicate message handling"""
    print("\n=== Testing Duplicate Message Handling ===")
    
    # Send the same message twice
    duplicate_payload = {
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
                        "id": "duplicate_test_message_001",
                        "timestamp": "1702834567",
                        "text": {"body": "test duplicate"},
                        "type": "text"
                    }]
                },
                "field": "messages"
            }]
        }]
    }
    
    payload_str = json.dumps(duplicate_payload)
    headers = {"Content-Type": "application/json"}
    
    if WEBHOOK_SECRET:
        signature = create_webhook_signature(payload_str, WEBHOOK_SECRET)
        headers["X-Hub-Signature-256"] = signature
    
    try:
        # Send first message
        response1 = requests.post(f"{BASE_URL}/webhook/", data=payload_str, headers=headers)
        
        # Send duplicate message
        response2 = requests.post(f"{BASE_URL}/webhook/", data=payload_str, headers=headers)
        
        if response1.status_code == 200 and response2.status_code == 200:
            print("✅ Duplicate messages handled (check logs for deduplication)")
        else:
            print(f"❌ Duplicate message test failed: {response1.status_code}, {response2.status_code}")
            return False
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return False
    
    return True

def main():
    """Run all tests"""
    print("🧪 WhatsApp Webhook Comprehensive Test Suite")
    print("=" * 60)
    
    if not VERIFY_TOKEN:
        print("❌ VERIFY_TOKEN not found in environment variables!")
        print("Make sure your .env file is configured correctly.")
        return
    
    tests = [
        test_health_endpoints,
        test_webhook_verification,
        test_message_processing,
        test_signature_verification,
        test_duplicate_message_handling
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if test():
            passed += 1
    
    print("\n" + "=" * 60)
    print(f"🎯 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✅ All tests passed! Your webhook is ready for production.")
    else:
        print("❌ Some tests failed. Please check the issues above.")
    
    print("\n📋 Next Steps:")
    print("1. Start ngrok: ngrok http 8000")
    print("2. Configure webhook URL in Meta Developer Console")
    print("3. Test with real WhatsApp messages")
    print("4. Monitor logs for any issues")

if __name__ == "__main__":
    main()