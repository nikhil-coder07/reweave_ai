from rest_framework.permissions import BasePermission


class IsFactoryOwner(BasePermission):
    """
    Allows access only if the object's factory matches
    the requesting user's factory.
    """
    message = "You do not have permission to access this factory's data."

    def has_object_permission(self, request, view, obj):
        # obj must have a 'factory' or 'user' field
        if hasattr(obj, 'factory'):
            return obj.factory == request.user.factory
        if hasattr(obj, 'user'):
            return obj.user == request.user
        return False