from rest_framework.permissions import BasePermission, SAFE_METHODS


class IsLibrarianOrAdmin(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated
            and request.user.role in ('librarian', 'admin')
        )


class IsAdminRole(BasePermission):
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated
            and request.user.role == 'admin'
        )


class IsOwnerOrStaff(BasePermission):
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return True
        if request.user.role in ('librarian', 'admin'):
            return True
        return getattr(obj, 'reader_id', None) == request.user.id