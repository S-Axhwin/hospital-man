from rest_framework.permissions import BasePermission


class IsAdmin(BasePermission):
    """Only Admin users."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_admin)


class IsDoctor(BasePermission):
    """Only Doctor users."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_doctor)


class IsPatient(BasePermission):
    """Only Patient users."""
    def has_permission(self, request, view):
        return bool(request.user and request.user.is_authenticated and request.user.is_patient)


class IsAdminOrDoctor(BasePermission):
    """Admin or Doctor."""
    def has_permission(self, request, view):
        return bool(
            request.user and request.user.is_authenticated and
            request.user.role in ['admin', 'doctor']
        )


class IsAdminOrReadOnly(BasePermission):
    """Admin can write; others read-only."""
    def has_permission(self, request, view):
        if request.method in ('GET', 'HEAD', 'OPTIONS'):
            return request.user and request.user.is_authenticated
        return request.user and request.user.is_authenticated and request.user.is_admin


class IsSelfOrAdmin(BasePermission):
    """User can only access their own data, or Admin can access all."""
    def has_object_permission(self, request, view, obj):
        if request.user.is_admin:
            return True
        # obj could be a User, Doctor, or Patient — check user field
        if hasattr(obj, 'user'):
            return obj.user == request.user
        return obj == request.user
