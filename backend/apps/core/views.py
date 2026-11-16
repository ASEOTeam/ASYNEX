from rest_framework import status
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    """
    Health check endpoint to verify API service status.
    Unauthenticated public endpoint.
    """
    permission_classes = [AllowAny]
    authentication_classes = []

    def get(self, request, *args, **kwargs):
        payload = {
            "status": "ok",
            "service": "asynex-api",
            "version": "v1",
        }
        return Response(payload, status=status.HTTP_200_OK)
