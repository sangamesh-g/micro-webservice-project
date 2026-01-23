from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from services.token_service import TokenService
'''
Login flow with AuthService and TokenService
User → POST /login
    ↓
AuthService.login()
    ↓
TokenService.issue_tokens()
    ↓
JWT library signs tokens
    ↓
Response {access, refresh}
'''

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
