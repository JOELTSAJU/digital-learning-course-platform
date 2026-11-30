
from rest_framework.permissions import BasePermission


def is_admin(user):
    if not user.is_authenticated:
        return False

    return (
        user.is_superuser
        or (
            hasattr(user, 'profile')
            and user.profile.role == 'Admin'
        )
    )


def has_role(user, role):
    if not user.is_authenticated:
        return False

    if is_admin(user):
        return True

    return (
        hasattr(user, 'profile')
        and user.profile.role == role
    )


class IsInstructorOrAdmin(BasePermission):

    def has_permission(self, request, view):
        return has_role(request.user, 'Instructor')


class IsOwnerOrAdmin(BasePermission):

    def has_object_permission(self, request, view, obj):
        return (
            is_admin(request.user)
            or obj.instructor_id == request.user.id
        )


class IsLearner(BasePermission):

    def has_permission(self, request, view):
        return has_role(request.user, 'Learner')
