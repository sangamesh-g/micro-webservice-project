from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from services.token_service import TokenService
'''
Login flow with AuthService and TokenService
Request                                 User → POST /login
  ↓
View (HTTP only)
  ↓
AuthService.login()
    ↓
TokenService.issue_tokens()
    ↓
JWT library signs tokens
    ↓
Response {access, refresh}
'''


"""
• Views = HTTP boundary layer
• Handles request → response only

RESPONSIBILITIES:

→ Accept HTTP request
→ Validate input via serializers
→ Call AuthService / TokenService
→ Return HTTP response
→ Handle HTTP errors & status codes

WHAT VIEWS MUST NOT DO:

❌ Authenticate users directly
❌ Generate or verify tokens
❌ Contain business rules
❌ Access JWT library directly

FLOW:
Client → View → Service → Response

BENEFITS:

→ Thin & readable views
→ Easy to change transport (REST → GraphQL)
→ Consistent API behavior
→ Better testing & debugging

RULE:
Views talk HTTP
Services talk business

"""

class RefreshTokenView(APIView):
    permission_classes = []

    def post(self, request):
        refresh = request.data.get("refresh")

        if not refresh:
            return Response(
                {"detail": "Refresh token required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        data = TokenService.refresh_access_token(refresh)
        return Response(data)
