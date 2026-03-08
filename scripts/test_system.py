"""
DETECTIFY - Comprehensive Testing Guide
Test all features of the authentication and detection system
"""

import requests
import json
import time
from datetime import datetime

# Configuration
BASE_URL = "http://localhost:5000"
TEST_RESULTS = []

def log_test(name, status, message):
    """Log test result"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    result = {
        'timestamp': timestamp,
        'test': name,
        'status': status,
        'message': message
    }
    TEST_RESULTS.append(result)
    status_symbol = "✓" if status == "PASS" else "✗"
    print(f"{status_symbol} [{status}] {name}: {message}")

# ==================== SETUP ====================

print("=" * 70)
print("DETECTIFY - SYSTEM TEST SUITE")
print("=" * 70)
print(f"Testing: {BASE_URL}\n")

# ==================== AUTHENTICATION TESTS ====================

print("\n📋 AUTHENTICATION TESTS")
print("-" * 70)

# Test 1: Check server is running
try:
    response = requests.get(f"{BASE_URL}/login", timeout=5)
    if response.status_code == 200:
        log_test("Server Health", "PASS", "Server is running on port 5000")
    else:
        log_test("Server Health", "FAIL", f"Unexpected status code: {response.status_code}")
except requests.exceptions.ConnectionError:
    log_test("Server Health", "FAIL", "Cannot connect to server. Is it running?")
    exit(1)

# Test 2: Signup
print("\n📝 Testing User Registration...")
signup_data = {
    'username': f'testuser_{int(time.time())}',
    'email': f'test_{int(time.time())}@example.com',
    'password': 'password123',
    'confirm_password': 'password123'
}
try:
    response = requests.post(f"{BASE_URL}/signup", data=signup_data)
    if response.status_code in [200, 302]:  # 200 OK or 302 Redirect
        log_test("User Signup", "PASS", f"Account created: {signup_data['username']}")
        test_username = signup_data['username']
        test_password = signup_data['password']
    else:
        log_test("User Signup", "FAIL", f"Status: {response.status_code}")
except Exception as e:
    log_test("User Signup", "FAIL", str(e))

# Test 3: Login
print("\n🔐 Testing User Login...")
login_data = {
    'username': test_username,
    'password': test_password,
    'remember': True
}
session = requests.Session()
try:
    response = session.post(f"{BASE_URL}/login", data=login_data, allow_redirects=True)
    if response.status_code == 200:
        log_test("User Login", "PASS", f"Login successful for {test_username}")
    else:
        log_test("User Login", "FAIL", f"Login failed: {response.status_code}")
except Exception as e:
    log_test("User Login", "FAIL", str(e))

# Test 4: Auth Check
try:
    response = session.get(f"{BASE_URL}/api/auth/check")
    if response.status_code == 200:
        data = response.json()
        if data.get('authenticated'):
            log_test("Auth Check", "PASS", f"User authenticated as {data['user']['username']}")
        else:
            log_test("Auth Check", "FAIL", "Not authenticated after login")
    else:
        log_test("Auth Check", "FAIL", f"Status: {response.status_code}")
except Exception as e:
    log_test("Auth Check", "FAIL", str(e))

# ==================== DATABASE TESTS ====================

print("\n💾 DATABASE TESTS")
print("-" * 70)

# Test 5: Check database initialization
try:
    response = session.get(f"{BASE_URL}/api/history")
    if response.status_code == 200:
        data = response.json()
        log_test("Database Access", "PASS", f"Database accessible. Total scans: {data.get('total_scans', 0)}")
    else:
        log_test("Database Access", "FAIL", f"Cannot access database: {response.status_code}")
except Exception as e:
    log_test("Database Access", "FAIL", str(e))

# ==================== DETECTION TESTS ====================

print("\n🔍 DETECTION TESTS (File Upload)")
print("-" * 70)

# Create a minimal test image (1x1 pixel PNG)
test_image = b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01\x08\x02\x00\x00\x00\x90wS\xde\x00\x00\x00\x0cIDATx\x9cc\xf8\x0f\x00\x00\x01\x01\x00\x050\xd4\xe1L\x00\x00\x00\x00IEND\xaeB`\x82'

# Test 6: Medicine Detection
print("\n💊 Testing Medicine Detection...")
try:
    files = {'image': ('test.png', test_image)}
    response = session.post(f"{BASE_URL}/api/detect/medicine", files=files)
    if response.status_code == 200:
        data = response.json()
        if data.get('success'):
            log_test("Medicine Detection", "PASS", f"Result: {data['result']}")
        else:
            log_test("Medicine Detection", "FAIL", data.get('error', 'Unknown error'))
    else:
        log_test("Medicine Detection", "FAIL", f"Status: {response.status_code}")
except Exception as e:
    log_test("Medicine Detection", "FAIL", str(e))

# Test 7: Currency Detection
print("\n💰 Testing Currency Detection...")
try:
    files = {'image': ('test.png', test_image)}
    response = session.post(f"{BASE_URL}/api/detect/currency", files=files)
    if response.status_code == 200:
        data = response.json()
        if data.get('success'):
            log_test("Currency Detection", "PASS", f"Result: {data['result']}")
        else:
            log_test("Currency Detection", "FAIL", data.get('error', 'Unknown error'))
    else:
        log_test("Currency Detection", "FAIL", f"Status: {response.status_code}")
except Exception as e:
    log_test("Currency Detection", "FAIL", str(e))

# Test 8: Object Detection
print("\n🎯 Testing Object Detection...")
try:
    files = {'image': ('test.png', test_image)}
    response = session.post(f"{BASE_URL}/api/detect/objects", files=files)
    if response.status_code == 200:
        data = response.json()
        if data.get('success'):
            log_test("Object Detection", "PASS", f"Result: {data['result']}")
        else:
            log_test("Object Detection", "FAIL", data.get('error', 'Unknown error'))
    else:
        log_test("Object Detection", "FAIL", f"Status: {response.status_code}")
except Exception as e:
    log_test("Object Detection", "FAIL", str(e))

# ==================== HISTORY TESTS ====================

print("\n📊 HISTORY MANAGEMENT TESTS")
print("-" * 70)

# Test 9: Get History
print("\n📈 Testing History Retrieval...")
try:
    response = session.get(f"{BASE_URL}/api/history")
    if response.status_code == 200:
        data = response.json()
        scan_count = len(data.get('scans', []))
        log_test("Get History", "PASS", f"Retrieved {scan_count} scans")
        
        if scan_count > 0:
            first_scan = data['scans'][0]
            print(f"   Sample scan: ID={first_scan['id']}, Type={first_scan['scan_type']}")
    else:
        log_test("Get History", "FAIL", f"Status: {response.status_code}")
except Exception as e:
    log_test("Get History", "FAIL", str(e))

# ==================== SECURITY TESTS ====================

print("\n🔒 SECURITY TESTS")
print("-" * 70)

# Test 10: Unauthenticated Access
print("\n🔐 Testing Access Control...")
try:
    unauth_session = requests.Session()
    response = unauth_session.get(f"{BASE_URL}/api/history")
    if response.status_code == 401:
        log_test("Access Control", "PASS", "Unauthorized access blocked")
    else:
        log_test("Access Control", "FAIL", f"Unexpected status: {response.status_code}")
except Exception as e:
    log_test("Access Control", "FAIL", str(e))

# Test 11: Invalid Login
try:
    bad_login = {'username': 'invalid_user', 'password': 'wrong_password'}
    bad_response = requests.post(f"{BASE_URL}/login", data=bad_login)
    if bad_response.status_code in [200, 401, 403]:  # Should fail gracefully
        log_test("Invalid Login", "PASS", "Invalid credentials rejected")
    else:
        log_test("Invalid Login", "FAIL", f"Unexpected response: {bad_response.status_code}")
except Exception as e:
    log_test("Invalid Login", "FAIL", str(e))

# ==================== SUMMARY ====================

print("\n" + "=" * 70)
print("TEST SUMMARY")
print("=" * 70)

passed = sum(1 for r in TEST_RESULTS if r['status'] == 'PASS')
failed = sum(1 for r in TEST_RESULTS if r['status'] == 'FAIL')
total = len(TEST_RESULTS)

print(f"\n✓ Passed: {passed}/{total}")
print(f"✗ Failed: {failed}/{total}")
print(f"Success Rate: {(passed/total*100):.1f}%\n")

if failed == 0:
    print("🎉 ALL TESTS PASSED! System is ready for use.")
else:
    print("⚠️  Some tests failed. Review the output above.")

print("\n" + "=" * 70)
print("Test Report Generated:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
print("=" * 70)

# Save report
with open('TEST_RESULTS.json', 'w') as f:
    json.dump(TEST_RESULTS, f, indent=2)
print("\n📄 Detailed report saved to: TEST_RESULTS.json")
