"""
Test script to verify JWT authentication between services

Steps:
1. Login to auth_service (port 8000)
2. Get access token
3. Use token to access sample_service (port 8001)
"""

import requests
import json


def test_jwt_verification():
    """Test JWT token verification across services"""
    
    print("=" * 70)
    print("TESTING JWT VERIFICATION BETWEEN SERVICES")
    print("=" * 70)
    
    # Step 1: Login to auth_service
    print("\n📝 Step 1: Login to auth_service (port 8000)")
    print("-" * 70)
    
    auth_service_url = "http://localhost:8000"
    login_url = f"{auth_service_url}/api/auth/login/"
    
    login_data = {
        "identifier": "test@example.com",
        "password": "testpass123"
    }
    
    try:
        response = requests.post(login_url, json=login_data)
        
        if response.status_code == 200:
            result = response.json()
            data = result.get('data', {})
            access_token = data['tokens']['access']
            
            print(f"✅ Login successful!")
            print(f"   User: {data['user']['email']}")
            print(f"   Access Token: {access_token[:50]}...")
        else:
            print(f"❌ Login failed: {response.status_code}")
            print(f"   Response: {response.json()}")
            return
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to auth_service. Is it running on port 8000?")
        return
    except Exception as e:
        print(f"❌ Error during login: {str(e)}")
        return
    
    # Step 2: Test public endpoint (no auth)
    print("\n📝 Step 2: Test public endpoint (no authentication)")
    print("-" * 70)
    
    sample_service_url = "http://localhost:8001"
    public_url = f"{sample_service_url}/api/public/"
    
    try:
        response = requests.get(public_url)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Public endpoint accessible")
            print(f"   Message: {data['message']}")
        else:
            print(f"❌ Failed: {response.status_code}")
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to sample_service. Is it running on port 8001?")
        return
    
    # Step 3: Test protected endpoint without token
    print("\n📝 Step 3: Test protected endpoint WITHOUT token")
    print("-" * 70)
    
    test_auth_url = f"{sample_service_url}/api/test-auth/"
    
    try:
        response = requests.get(test_auth_url)
        
        if response.status_code == 401:
            print(f"✅ Correctly rejected (401 Unauthorized)")
            print(f"   Detail: {response.json().get('detail', 'No credentials provided')}")
        else:
            print(f"⚠️ Unexpected status: {response.status_code}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    # Step 4: Test protected endpoint WITH token
    print("\n📝 Step 4: Test protected endpoint WITH token from auth_service")
    print("-" * 70)
    
    headers = {
        "Authorization": f"Bearer {access_token}"
    }
    
    try:
        response = requests.get(test_auth_url, headers=headers)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ JWT verification successful!")
            print(f"\n   Service: {data['service']}")
            print(f"   Message: {data['message']}")
            print(f"\n   User Info:")
            print(f"   - User ID: {data['user_info']['user_id']}")
            print(f"   - Username: {data['user_info']['username']}")
            print(f"   - Email: {data['user_info']['email']}")
            print(f"   - Full Name: {data['user_info']['full_name']}")
            print(f"   - Is Staff: {data['user_info']['is_staff']}")
            
            print(f"\n   Token Payload:")
            for key, value in data['token_payload'].items():
                if key not in ['exp', 'iat']:  # Skip timestamps for readability
                    print(f"   - {key}: {value}")
        else:
            print(f"❌ Failed: {response.status_code}")
            print(f"   Response: {response.json()}")
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    print("\n" + "=" * 70)
    print("TEST COMPLETED")
    print("=" * 70)
    
    print("\n✅ Summary:")
    print("   - auth_service issues tokens (signs with private key)")
    print("   - sample_service verifies tokens (validates with public key)")
    print("   - No shared database needed!")
    print("   - User info extracted from token claims")


if __name__ == "__main__":
    test_jwt_verification()
