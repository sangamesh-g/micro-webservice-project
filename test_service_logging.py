"""
Test Service-to-Service Communication Logging

This script demonstrates the comprehensive logging for service-to-service communication.
It will make various requests and show the logging output.

REQUIREMENTS:
1. auth_service running on port 8000
2. sample_service running on port 8001
3. User account created (use example_session_client.py first)

Run this script and watch the console output from both services to see the logging!
"""

import requests
import time


def print_section(title):
    """Print a section header"""
    print("\n" + "="*80)
    print(f"  {title}")
    print("="*80 + "\n")


def test_service_to_service_logging():
    """Test service-to-service communication with logging"""
    
    AUTH_SERVICE = "http://127.0.0.1:8000"
    SAMPLE_SERVICE = "http://127.0.0.1:8001"
    
    print_section("SERVICE-TO-SERVICE COMMUNICATION LOGGING TEST")
    
    # Step 1: Login to get JWT token
    print_section("STEP 1: Login to Auth Service")
    print("This will NOT trigger service-to-service auth (no service headers)")
    print("Watch auth_service console - you should NOT see service auth logs\n")
    
    login_data = {
        "identifier": "sangam@gmail.com",  # Change to your user
        "password": "Sangam@2004"
    }
    
    try:
        response = requests.post(
            f"{AUTH_SERVICE}/api/auth/login/",
            json=login_data,
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            access_token = data['access_token']
            print(f"✅ Login successful!")
            print(f"   User: {data['user']['email']}")
            print(f"   Token: {access_token[:30]}...\n")
        else:
            print(f"❌ Login failed: {response.status_code}")
            print(f"   Response: {response.json()}")
            print("\n⚠️  Update the login credentials in this script!")
            return
    except Exception as e:
        print(f"❌ Cannot connect to auth_service: {e}")
        return
    
    time.sleep(2)
    
    # Step 2: Test service-to-service request (sample_service -> auth_service)
    print_section("STEP 2: Service-to-Service Request")
    print("Sample Service calls Auth Service to fetch user profile")
    print("Watch BOTH service consoles - you should see:")
    print("  - [SAMPLE_SERVICE] Making request to AUTH_SERVICE")
    print("  - [AUTH_SERVICE] Incoming Request with service headers")
    print("  - [AUTH_SERVICE] Service 'sample_service' authenticated")
    print("  - [AUTH_SERVICE] Profile request from service: sample_service")
    print("  - [SAMPLE_SERVICE] Response received from AUTH_SERVICE\n")
    
    input("Press Enter to make the request...")
    
    try:
        response = requests.get(
            f"{SAMPLE_SERVICE}/api/services/user-profile/",
            headers={"Authorization": f"Bearer {access_token}"},
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ Service-to-service request successful!")
            print(f"   Source: {data.get('source')}")
            print(f"   Fetched by: {data.get('fetched_by')}")
            print(f"   Profile ID: {data.get('profile', {}).get('id')}\n")
        else:
            print(f"\n❌ Request failed: {response.status_code}")
            print(f"   Response: {response.json()}\n")
    except Exception as e:
        print(f"\n❌ Request failed: {e}\n")
    
    time.sleep(2)
    
    # Step 3: Test health check with service auth
    print_section("STEP 3: Health Check with Service Authentication")
    print("Direct call to sample_service health endpoint WITH service headers")
    print("Watch sample_service console - you should see:")
    print("  - [SAMPLE_SERVICE] Incoming Request to /api/health/")
    print("  - Service Name: auth_service")
    print("  - [SAMPLE_SERVICE] Service 'auth_service' authenticated successfully\n")
    
    input("Press Enter to make the request...")
    
    # Get service credentials from sample_service .env
    SERVICE_TOKEN = "sample-service-secret-token-2024"  # Should match sample_service SERVICE_TOKEN
    SERVICE_NAME = "sample_service"  # This is what sample_service calls itself
    
    # Actually, we're calling sample_service AS auth_service
    try:
        response = requests.get(
            f"{SAMPLE_SERVICE}/api/health/",
            headers={
                "X-Service-Token": "auth-service-secret-token-2024",  # auth_service token in sample's ALLOWED_SERVICES
                "X-Service-Name": "auth_service"
            },
            timeout=5
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✅ Service auth successful!")
            print(f"   Service: {data.get('service')}")
            print(f"   Status: {data.get('status')}")
            print(f"   Is Service Request: {data.get('is_service_request')}")
            print(f"   Calling Service: {data.get('calling_service')}\n")
        else:
            print(f"\n❌ Request failed: {response.status_code}")
            print(f"   Response: {response.json()}\n")
    except Exception as e:
        print(f"\n❌ Request failed: {e}\n")
    
    time.sleep(2)
    
    # Step 4: Test invalid service token
    print_section("STEP 4: Invalid Service Token (Error Case)")
    print("Call with WRONG service token to see error logging")
    print("Watch sample_service console - you should see:")
    print("  - [SAMPLE_SERVICE] Incoming Request")
    print("  - ❌ [SAMPLE_SERVICE] Service token INVALID\n")
    
    input("Press Enter to test error case...")
    
    try:
        response = requests.get(
            f"{SAMPLE_SERVICE}/api/health/",
            headers={
                "X-Service-Token": "WRONG-TOKEN-123",
                "X-Service-Name": "auth_service"
            },
            timeout=5
        )
        
        print(f"\n❌ Response status: {response.status_code} (Expected 403)")
        print(f"   Error: {response.json()}\n")
    except Exception as e:
        print(f"\n❌ Request failed: {e}\n")
    
    time.sleep(2)
    
    # Step 5: Test unauthorized service
    print_section("STEP 5: Unauthorized Service (Error Case)")
    print("Call with service name NOT in ALLOWED_SERVICES")
    print("Watch sample_service console - you should see:")
    print("  - [SAMPLE_SERVICE] Incoming Request")
    print("  - ❌ [SAMPLE_SERVICE] Service 'unknown_service' NOT in allowed list\n")
    
    input("Press Enter to test unauthorized service...")
    
    try:
        response = requests.get(
            f"{SAMPLE_SERVICE}/api/health/",
            headers={
                "X-Service-Token": "some-token",
                "X-Service-Name": "unknown_service"
            },
            timeout=5
        )
        
        print(f"\n❌ Response status: {response.status_code} (Expected 403)")
        print(f"   Error: {response.json()}\n")
    except Exception as e:
        print(f"\n❌ Request failed: {e}\n")
    
    print_section("TEST COMPLETE")
    print("Check the console output from both services to see all the logging!")
    print("\nKey things to look for:")
    print("  ✅ [SAMPLE_SERVICE] Making request to AUTH_SERVICE")
    print("  ✅ [AUTH_SERVICE] Incoming Request")
    print("  ✅ Service authenticated successfully")
    print("  ✅ Response received")
    print("  ❌ Error cases with clear messages\n")


if __name__ == "__main__":
    test_service_to_service_logging()
