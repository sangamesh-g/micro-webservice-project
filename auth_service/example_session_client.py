"""
Example API Client for Session Management

This demonstrates how to use the session management endpoints
in a real application.
"""

import requests
import hashlib
import json


class SessionAPIClient:
    """Client for interacting with session management API"""
    
    def __init__(self, base_url="http://localhost:8000"):
        self.base_url = base_url
        self.access_token = None
        self.refresh_token = None
        self.session_id = None
    
    def login(self, email, password):
        """
        Login and establish a session
        
        Args:
            email: User email
            password: User password
        """
        response = requests.post(
            f"{self.base_url}/api/auth/login/",
            json={
                "identifier": email,
                "password": password
            }
        )
        
        if response.status_code == 200:
            result = response.json()
            data = result.get('data', {})
            self.access_token = data['tokens']['access']
            self.refresh_token = data['tokens']['refresh']
            self.session_id = data['tokens'].get('session_id')
            print(f"✅ Login successful!")
            print(f"   Session ID: {self.session_id}")
            return result
        else:
            print(f"❌ Login failed: {response.status_code}")
            print(response.json())
            return None
    
    def list_sessions(self):
        """List all active sessions"""
        if not self.access_token:
            print("❌ Not authenticated. Please login first.")
            return None
        
        response = requests.get(
            f"{self.base_url}/api/auth/sessions/",
            headers={"Authorization": f"Bearer {self.access_token}"}
        )
        
        if response.status_code == 200:
            result = response.json()
            sessions = result.get('data', {}).get('sessions', [])
            print(f"\n📱 Active Sessions ({len(sessions)}):")
            for i, session in enumerate(sessions, 1):
                current = "🟢 CURRENT" if session['is_current'] else ""
                print(f"\n{i}. IP: {session['ip_address']} {current}")
                print(f"   ID: {session['id']}")
                print(f"   Active: {session['is_active']}")
                print(f"   Created: {session['created_at']}")
                print(f"   Last Active: {session['last_activity']}")
            return sessions
        else:
            print(f"❌ Failed to list sessions: {response.status_code}")
            try:
                error_data = response.json()
                print(f"   Error: {error_data}")
            except:
                print(f"   Response: {response.text}")
            return None
    
    def get_session_details(self, session_id):
        """Get detailed information about a session"""
        if not self.access_token:
            print("❌ Not authenticated. Please login first.")
            return None
        
        response = requests.get(
            f"{self.base_url}/api/auth/sessions/{session_id}/",
            headers={"Authorization": f"Bearer {self.access_token}"}
        )
        
        if response.status_code == 200:
            result = response.json()
            data = result.get('data', {})
            print(f"\n📱 Session Details:")
            print(f"   ID: {data['id']}")
            print(f"   IP: {data['ip_address']}")
            print(f"   Active: {data['is_active']}")
            print(f"   Current: {data['is_current']}")
            print(f"   Expired: {data['is_expired']}")
            print(f"   Created: {data['created_at']}")
            print(f"   Last Active: {data['last_activity']}")
            print(f"   Expires: {data['expires_at']}")
            return data
        else:
            print(f"❌ Failed to get session details: {response.status_code}")
            return None
    
    def revoke_session(self, session_id):
        """Revoke a specific session"""
        if not self.access_token:
            print("❌ Not authenticated. Please login first.")
            return None
        
        response = requests.delete(
            f"{self.base_url}/api/auth/sessions/{session_id}/revoke/",
            headers={"Authorization": f"Bearer {self.access_token}"}
        )
        
        if response.status_code == 200:
            print(f"✅ Session revoked successfully")
            return True
        else:
            result = response.json()
            print(f"❌ Failed to revoke session: {result.get('detail', 'Unknown error')}")
            return False
    
    def revoke_all_other_sessions(self):
        """Revoke all sessions except the current one"""
        if not self.access_token:
            print("❌ Not authenticated. Please login first.")
            return None
        
        response = requests.post(
            f"{self.base_url}/api/auth/sessions/revoke-all/",
            headers={"Authorization": f"Bearer {self.access_token}"}
        )
        
        if response.status_code == 200:
            data = response.json()
            count = data['data']['revoked_count']
            result = response.json()
            count = result.get('data', {}).get('revoked_count', 0)
        else:
            print(f"❌ Failed to revoke sessions: {response.status_code}")
            return None
    
    def logout(self):
        """Logout and end current session"""
        if not self.access_token:
            print("❌ Not authenticated. Please login first.")
            return None
        
        response = requests.post(
            f"{self.base_url}/api/auth/logout/",
            headers={"Authorization": f"Bearer {self.access_token}"},
            json={
                "refresh": self.refresh_token
            }
        )
        
        if response.status_code == 200:
            print("✅ Logged out successfully")
            self.access_token = None
            self.refresh_token = None
            self.session_id = None
            return True
        else:
            print(f"❌ Logout failed: {response.status_code}")
            return False


def demo_session_management():
    """
    Demo script showing session management workflow
    """
    print("=" * 60)
    print("SESSION MANAGEMENT API DEMO")
    print("=" * 60)
    
    # Initialize client
    client = SessionAPIClient("http://localhost:8000")
    
    # 1. Login
    print("\n🔐 Step 1: Login")
    print("-" * 60)
    client.login(
        email="test@example.com",
        password="testpass123"
    )
    
    # 2. List sessions
    print("\n📋 Step 2: List Active Sessions")
    print("-" * 60)
    sessions = client.list_sessions()
    
    # 3. Get details of current session
    if sessions:
        print("\n🔍 Step 3: Get Current Session Details")
        print("-" * 60)
        current_session = next((s for s in sessions if s['is_current']), None)
        if current_session:
            client.get_session_details(current_session['id'])
    
    # 4. Info about multiple sessions
    print("\n📱 Step 4: Multiple Sessions")
    print("-" * 60)
    print("Note: To test multiple sessions, login from different devices/browsers")
    print("Each login creates a new session tracked by IP address")
    
    # 5. List all sessions again
    print("\n📋 Step 5: List All Sessions")
    print("-" * 60)
    sessions = client.list_sessions()
    
    # 6. Revoke a specific session (if more than one)
    if sessions and len(sessions) > 1:
        print("\n🚫 Step 6: Revoke Oldest Session")
        print("-" * 60)
        # Find the oldest non-current session
        other_sessions = [s for s in sessions if not s['is_current']]
        if other_sessions:
            oldest = other_sessions[0]
            print(f"Revoking session: {oldest['ip_address']}")
            client.revoke_session(oldest['id'])
    else:
        print("\n⚠️ Step 6: Skipped - Only one session active")
    
    # 7. Try to revoke all other sessions
    print("\n🚫 Step 7: Revoke All Other Sessions")
    print("-" * 60)
    client.revoke_all_other_sessions()
    
    # 8. Final session list
    print("\n📋 Step 8: Final Session List")
    print("-" * 60)
    client.list_sessions()
    
    # 9. Logout
    print("\n👋 Step 9: Logout")
    print("-" * 60)
    client.logout()
    
    print("\n" + "=" * 60)
    print("DEMO COMPLETED")
    print("=" * 60)


if __name__ == "__main__":
    # Run the demo
    demo_session_management()
    
    # Or use the client directly
    # client = SessionAPIClient()
    # client.login("your@email.com", "your_password")
    # client.list_sessions()
