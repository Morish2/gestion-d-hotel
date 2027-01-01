from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied

def est_admin(u):
    return u.is_superuser or u.role == "admin"

def acces(admin=False):
    def deco(vue):
        @wraps(vue)
        @login_required
        def verifier(request, *args, **kwargs):
            if not (est_admin(request.user) if admin else request.user.est_personnel):
                raise PermissionDenied
            return vue(request, *args, **kwargs)
        return verifier
    return deco
