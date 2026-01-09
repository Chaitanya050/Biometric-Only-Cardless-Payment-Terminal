#!/usr/bin/env python3
"""
Quick system test script
Tests the hardcoded bank account and basic API endpoints
"""

import requests
import json

BASE_URL_BANK = "http://localhost:8000"
BASE_URL_WALLET = "http://localhost:8001"
BASE_URL_POS = "http://localhost:8002"

def test_bank_validation():
    """Test bank account validation"""
    print("\n🧪 Testing Bank Account Validation...")
    url = f"{BASE_URL_BANK}/bank/validate"
    data = {
        "account_number": "50100012345678",
        "ifsc_code": "HDFC0001234",
        "holder_name": "Anuj Khatik"
    }
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            if result.get("valid"):
                print("✅ Bank account validation PASSED")
                print(f"   Holder: {result.get('holder_name')}")
                print(f"   Bank: {result.get('bank_name')}")
                return True
            else:
                print("❌ Bank account validation FAILED - Account not valid")
                return False
        else:
            print(f"❌ Bank account validation FAILED - Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Bank account validation FAILED - Error: {e}")
        return False

def test_bank_balance():
    """Test getting account balance"""
    print("\n🧪 Testing Account Balance...")
    url = f"{BASE_URL_BANK}/account/balance"
    params = {"account_number": "50100012345678"}
    try:
        response = requests.get(url, params=params)
        if response.status_code == 200:
            result = response.json()
            print("✅ Balance check PASSED")
            print(f"   Account: {result.get('account_number')}")
            print(f"   Balance: ₹{result.get('balance'):,.2f}")
            return True
        else:
            print(f"❌ Balance check FAILED - Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Balance check FAILED - Error: {e}")
        return False

def test_wallet_register():
    """Test wallet user registration"""
    print("\n🧪 Testing Wallet User Registration...")
    url = f"{BASE_URL_WALLET}/auth/register"
    data = {
        "phone_number": "+919876543210",
        "email": "test@example.com",
        "full_name": "Test User",
        "password": "password123"
    }
    try:
        response = requests.post(url, json=data)
        if response.status_code == 200:
            result = response.json()
            print("✅ User registration PASSED")
            print(f"   User ID: {result.get('user_id')}")
            return True
        elif response.status_code == 400:
            print("⚠️  User already exists (this is OK)")
            return True
        else:
            print(f"❌ User registration FAILED - Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ User registration FAILED - Error: {e}")
        return False

def test_pos_payment_modes():
    """Test POS payment modes"""
    print("\n🧪 Testing POS Payment Modes...")
    url = f"{BASE_URL_POS}/pos/payment-modes"
    try:
        response = requests.get(url)
        if response.status_code == 200:
            modes = response.json()
            print("✅ Payment modes retrieval PASSED")
            print(f"   Found {len(modes)} payment modes:")
            for mode in modes:
                print(f"   - {mode.get('mode_name')} ({mode.get('mode_code')})")
            return True
        else:
            print(f"❌ Payment modes retrieval FAILED - Status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Payment modes retrieval FAILED - Error: {e}")
        return False

def test_health_checks():
    """Test all health check endpoints"""
    print("\n🧪 Testing Health Checks...")
    services = [
        ("Bank Backend", BASE_URL_BANK),
        ("Wallet Backend", BASE_URL_WALLET),
        ("POS Backend", BASE_URL_POS),
    ]
    all_healthy = True
    for name, url in services:
        try:
            response = requests.get(f"{url}/health", timeout=5)
            if response.status_code == 200:
                print(f"✅ {name} is healthy")
            else:
                print(f"❌ {name} health check failed - Status: {response.status_code}")
                all_healthy = False
        except Exception as e:
            print(f"❌ {name} is not responding - Error: {e}")
            all_healthy = False
    return all_healthy

def main():
    print("=" * 60)
    print("🧪 Biometric Payment System - System Test")
    print("=" * 60)
    
    results = []
    
    # Test health checks first
    results.append(("Health Checks", test_health_checks()))
    
    # Test bank endpoints
    results.append(("Bank Validation", test_bank_validation()))
    results.append(("Bank Balance", test_bank_balance()))
    
    # Test wallet endpoints
    results.append(("Wallet Registration", test_wallet_register()))
    
    # Test POS endpoints
    results.append(("POS Payment Modes", test_pos_payment_modes()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    passed = sum(1 for _, result in results if result)
    total = len(results)
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready.")
    else:
        print("\n⚠️  Some tests failed. Check backend services are running.")
        print("   Make sure all backends are started:")
        print("   - Bank Backend: http://localhost:8000")
        print("   - Wallet Backend: http://localhost:8001")
        print("   - POS Backend: http://localhost:8002")

if __name__ == "__main__":
    main()

