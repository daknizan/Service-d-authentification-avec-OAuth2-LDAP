from oauth2_provider.contrib.rest_framework import TokenHasScope
from rest_framework import permissions, viewsets
from rest_framework.response import Response
from rest_framework.views import APIView

from authorization.permissions import HasRole
from .models import User
from .serializers import UserSerializer


class MeView(APIView):
    permission_classes = [permissions.IsAuthenticated, TokenHasScope]
    required_scopes = ["read"]

    def get(self, request):
        return Response(UserSerializer(request.user).data)


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.prefetch_related("groups").all()
    serializer_class = UserSerializer
    permission_classes = [permissions.IsAuthenticated, TokenHasScope, HasRole]
    required_scopes = ["admin"]
    required_roles = ["security_admin", "iam_admin"]
