from django.contrib import admin
from django.urls import include, path
from oauth2_provider.views import IntrospectTokenView, RevokeTokenView
from rest_framework.routers import DefaultRouter

from accounts.views import MeView, UserViewSet
from audit.views import AuditEventViewSet
from authorization.views import RoleViewSet

router = DefaultRouter()
router.register("users", UserViewSet, basename="user")
router.register("roles", RoleViewSet, basename="role")
router.register("audit-events", AuditEventViewSet, basename="audit-event")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("oauth/", include("oauth2_provider.urls", namespace="oauth2_provider")),
    path("oauth/introspect/", IntrospectTokenView.as_view(), name="token-introspection"),
    path("oauth/revoke/", RevokeTokenView.as_view(), name="token-revoke"),
    path("api/v1/auth/me/", MeView.as_view(), name="auth-me"),
    path("api/v1/", include(router.urls)),
    path("api-auth/", include("rest_framework.urls")),
]
