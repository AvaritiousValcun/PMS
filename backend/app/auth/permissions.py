"""Role -> permission matrix and object-level checks (pure Python).
The backend enforces this; hiding frontend menus is only cosmetic."""

PERMISSIONS = {
    'admin': {
        'users:manage', 'audit:view', 'rules:manage', 'settings:manage',
        'stats:system', 'members:read', 'accounts:read',
        'benefits:read', 'benefits:approve', 'interest:post',
    },
    'officer': {
        'members:read', 'members:write', 'employers:read', 'employers:write',
        'contributions:read', 'contributions:write', 'contributions:verify',
        'accounts:read', 'calculations:run', 'reports:generate', 'stats:operations',
        'benefits:read', 'benefits:request', 'beneficiaries:write',
    },
    'auditor': {
        'members:read', 'contributions:read', 'transactions:read', 'accounts:read',
        'audit:view', 'employers:read', 'reports:generate', 'stats:finance',
        'benefits:read',
    },
    # a member's rights apply to THEIR OWN records only (see can_access_member)
    'member': {'self:read', 'self:beneficiaries', 'calculations:run_self', 'ai:use'},
}

ALL_ROLES = tuple(PERMISSIONS)


def permissions_for(roles) -> set:
    out = set()
    for r in roles:
        out |= PERMISSIONS.get(r, set())
    return out


def has_permission(roles, permission: str) -> bool:
    return permission in permissions_for(roles)


def can_access_member(roles, user_member_id, target_member_id) -> bool:
    """Staff roles with members:read may view any member; a plain member may
    only view their own profile/account/contributions."""
    if has_permission(roles, 'members:read'):
        return True
    return (has_permission(roles, 'self:read')
            and user_member_id is not None
            and user_member_id == target_member_id)
