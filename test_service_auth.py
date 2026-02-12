"""
Service-to-Service Authentication Test

This script demonstrates how services authenticate with each other using service tokens.

Test Scenarios:
1. Valid service request with correct token
2. Invalid service request with wrong token
3. Missing service header
4. Regular user JWT request (should not be affected)
"""

import requests
import json


def test_service_auth():
    """Test service-to-service authentication"""
    
    # Service URLs
    AUTH_SERVICE_URL = "http://127.0.0.1:8000"
    SAMPLE_SERVICE_URL = "http://127.0.0.1:8001"
    
    # Service credentials from settings
    SAMPLE_SERVICE_NAME = "sample_service"
    SAMPLE_SERVICE_TOKEN = "sample-service-secret-token-2024"
    
    AUTH_SERVICE_NAME = "auth_service"
    AUTH_SERVICE_TOKEN = "auth-service-secret-token-2024"
    
    print("=" * 80)
    print("SERVICE-TO-SERVICE AUTHENTICATION TEST")
    print("=" * 80)
    
    # Test 1: Valid service request to auth_service from sample_service
    print("\n1. Valid Service Request (sample_service → auth_service)")
    print("-" * 80)
    try:
        response = requests.get(
            f"{AUTH_SERVICE_URL}/api/auth/health/",
            headers={
                "X-Service-Token": SAMPLE_SERVICE_TOKEN,
                "X-Service-Name": SAMPLE_SERVICE_NAME,
            },
            timeout=5
        )
        print(f"✅ Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Status Code: {e.response.status_code}")
            try:
                print(f"Response: {json.dumps(e.response.json(), indent=2)}")
            except:
                print(f"Response: {e.response.text}")
    
    # Test 2: Invalid service token
    print("\n\n2. Invalid Service Token (wrong token)")
    print("-" * 80)
    try:
        response = requests.get(
            f"{AUTH_SERVICE_URL}/api/auth/health/",
            headers={
                "X-Service-Token": "wrong-token-123",
                "X-Service-Name": SAMPLE_SERVICE_NAME,
            },
            timeout=5
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except requests.exceptions.RequestException as e:
        print(f"✅ Expected rejection:")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Status Code: {e.response.status_code}")
            try:
                print(f"Response: {json.dumps(e.response.json(), indent=2)}")
            except:
                print(f"Response: {e.response.text}")
    
    # Test 3: Unknown service
    print("\n\n3. Unknown Service (not in ALLOWED_SERVICES)")
    print("-" * 80)
    try:
        response = requests.get(
            f"{AUTH_SERVICE_URL}/api/auth/health/",
            headers={
                "X-Service-Token": "some-token",
                "X-Service-Name": "unknown_service",
            },
            timeout=5
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except requests.exceptions.RequestException as e:
        print(f"✅ Expected rejection:")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Status Code: {e.response.status_code}")
            try:
                print(f"Response: {json.dumps(e.response.json(), indent=2)}")
            except:
                print(f"Response: {e.response.text}")
    
    # Test 4: Missing service name header
    print("\n\n4. Missing Service Name Header")
    print("-" * 80)
    try:
        response = requests.get(
            f"{AUTH_SERVICE_URL}/api/auth/health/",
            headers={
                "X-Service-Token": SAMPLE_SERVICE_TOKEN,
                # Missing X-Service-Name
            },
            timeout=5
        )
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except requests.exceptions.RequestException as e:
        print(f"✅ Expected rejection:")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Status Code: {e.response.status_code}")
            try:
                print(f"Response: {json.dumps(e.response.json(), indent=2)}")
            except:
                print(f"Response: {e.response.text}")
    
    # Test 5: Valid service request (auth_service → sample_service)
    print("\n\n5. Valid Service Request (auth_service → sample_service)")
    print("-" * 80)
    try:
        response = requests.get(
            f"{SAMPLE_SERVICE_URL}/api/info/",
            headers={
                "X-Service-Token": AUTH_SERVICE_TOKEN,
                "X-Service-Name": AUTH_SERVICE_NAME,
            },
            timeout=5
        )
        print(f"✅ Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except requests.exceptions.RequestException as e:
        print(f"❌ Request failed: {e}")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Status Code: {e.response.status_code}")
            try:
                print(f"Response: {json.dumps(e.response.json(), indent=2)}")
            except:
                print(f"Response: {e.response.text}")
    
    # Test 6: Regular request without service headers (should work if endpoint allows)
    print("\n\n6. Regular Request Without Service Headers")
    print("-" * 80)
    try:
        response = requests.get(
            f"{SAMPLE_SERVICE_URL}/api/public/",
            timeout=5
        )
        print(f"✅ Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
    except requests.exceptions.RequestException as e:
        print(f"Request result:")
        if hasattr(e, 'response') and e.response is not None:
            print(f"Status Code: {e.response.status_code}")
            try:
                print(f"Response: {json.dumps(e.response.json(), indent=2)}")
            except:
                print(f"Response: {e.response.text}")
    
    print("\n" + "=" * 80)
    print("TEST COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    test_service_auth()
