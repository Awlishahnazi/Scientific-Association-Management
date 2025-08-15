from rest_framework.permissions import BasePermission, SAFE_METHODS

class IsAdmin(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            hasattr(request.user, 'userprofile') and
            request.user.userprofile.role == 'admin'
        )

class IsMember(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            hasattr(request.user, 'userprofile') and
            request.user.userprofile.role == 'member'
        )

class IsAdminOrMember(BasePermission):
    def has_permission(self, request, view):
        return (
            request.user.is_authenticated and
            hasattr(request.user, 'userprofile') and
            request.user.userprofile.role in ['admin', 'member']
        )

class IsOwnerOrAdmin(BasePermission):
    """
    Only allow owners of an object or admins to access/modify it.
    """
    def has_object_permission(self, request, view, obj):
        return (
            (hasattr(request.user, 'userprofile') and
             request.user.userprofile.role == 'admin') or
            obj.user == request.user
        )
