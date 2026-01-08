#!/usr/bin/env python3
"""
Test runner for WhatsApp Business Bot Platform
"""
import subprocess
import sys
import os

def run_tests():
    """Run all tests"""
    print("🧪 Running WhatsApp Business Bot Platform Tests...")
    
    # Set environment variables for testing
    os.environ["WHATSAPP_TOKEN"] = "test_token"
    os.environ["VERIFY_TOKEN"] = "test_verify_token"
    os.environ["PHONE_NUMBER_ID"] = "test_phone_id"
    
    try:
        # Run pytest
        result = subprocess.run([
            sys.executable, "-m", "pytest", 
            "tests/", 
            "-v", 
            "--tb=short"
        ], check=True)
        
        print("✅ All tests passed!")
        return True
        
    except subprocess.CalledProcessError as e:
        print(f"❌ Tests failed with exit code: {e.returncode}")
        return False
    except FileNotFoundError:
        print("❌ pytest not found. Please install test dependencies:")
        print("pip install pytest pytest-asyncio")
        return False

if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)