import pytest
from django.contrib.auth.models import Group

from accounts.models import User
from authorization.models import LdapGroupRoleMapping, Role, UserRole
from authorization.services import sync_roles_from_ldap_groups


@pytest.mark.django_db
def test_sync_roles_from_ldap_groups_assigns_mapped_roles():
    user = User.objects.create_user(username="jdupont")
    group = Group.objects.create(name="ldap-security-admins")
    user.groups.add(group)
    role = Role.objects.create(code="security_admin", name="Security admin")
    LdapGroupRoleMapping.objects.create(ldap_group_name=group.name, role=role)

    sync_roles_from_ldap_groups(user)

    assert UserRole.objects.filter(user=user, role=role, source="ldap", is_active=True).exists()


@pytest.mark.django_db
def test_sync_roles_from_ldap_groups_deactivates_removed_roles():
    user = User.objects.create_user(username="jdupont")
    role = Role.objects.create(code="security_admin", name="Security admin")
    UserRole.objects.create(user=user, role=role, source="ldap", is_active=True)

    sync_roles_from_ldap_groups(user)

    assert UserRole.objects.get(user=user, role=role).is_active is False
