from rest_framework import serializers

from authorization.models import Role
from .models import User


class RoleSummarySerializer(serializers.ModelSerializer):
    class Meta:
        model = Role
        fields = ["code", "name", "description"]


class UserSerializer(serializers.ModelSerializer):
    groups = serializers.SlugRelatedField(many=True, read_only=True, slug_field="name")
    roles = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "first_name",
            "last_name",
            "is_active",
            "ldap_dn",
            "last_ldap_sync_at",
            "groups",
            "roles",
        ]
        read_only_fields = fields

    def get_roles(self, obj: User) -> list[dict]:
        roles = Role.objects.for_user(obj)
        return RoleSummarySerializer(roles, many=True).data
