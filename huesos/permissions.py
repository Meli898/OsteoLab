from rest_framework.permissions import SAFE_METHODS, BasePermission


class EsqueletoPermission(BasePermission):
    """
    Permisos a nivel de objeto con Guardian:
    - GET: requiere view_esqueleto
    - POST/PUT/PATCH: requiere change_esqueleto
    - DELETE: requiere delete_esqueleto
    """

    def has_object_permission(self, request, view, obj):
        user = request.user
        if request.method in SAFE_METHODS:
            return user.has_perm("huesos.view_esqueleto", obj)
        if request.method == "DELETE":
            return user.has_perm("huesos.delete_esqueleto", obj)
        return user.has_perm("huesos.change_esqueleto", obj)
