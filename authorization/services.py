from django.contrib.auth.models import Group

from .models import LdapGroupRoleMapping, UserRole


def sync_roles_from_ldap_groups(user) -> None:
    group_names = list(user.groups.values_list("name", flat=True))
    mappings = LdapGroupRoleMapping.objects.filter(
        ldap_group_name__in=group_names,
        is_active=True,
        role__is_active=True,
    ).select_related("role")

    desired_role_ids = {mapping.role_id for mapping in mappings}

    UserRole.objects.filter(user=user, source="ldap").exclude(role_id__in=desired_role_ids).update(is_active=False)
    for role_id in desired_role_ids:
        UserRole.objects.update_or_create(
            user=user,
            role_id=role_id,
            source="ldap",
            defaults={"is_active": True},
        )


def create_default_role_mapping(ldap_group_name: str, role_code: str, role_name: str) -> LdapGroupRoleMapping:
    from .models import Role

    Group.objects.get_or_create(name=ldap_group_name)
    role, _ = Role.objects.get_or_create(code=role_code, defaults={"name": role_name})
    mapping, _ = LdapGroupRoleMapping.objects.get_or_create(ldap_group_name=ldap_group_name, role=role)
    return mapping
