from rest_framework import serializers

from .models import LdapGroupRoleMapping, Role


class LdapGroupRoleMappingSerializer(serializers.ModelSerializer):
    class Meta:
        model = LdapGroupRoleMapping
        fields = ["ldap_group_name", "is_active"]


class RoleSerializer(serializers.ModelSerializer):
    ldap_mappings = LdapGroupRoleMappingSerializer(many=True, read_only=True)

    class Meta:
        model = Role
        fields = ["id", "code", "name", "description", "is_active", "ldap_mappings"]
